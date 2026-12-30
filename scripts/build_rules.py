#!/usr/bin/env python3
"""Build auto-updating Anywhere (.arrs) routing rule sets.

Uses only the Python 3 standard library so GitHub Actions needs zero pip installs.
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
ICONS_DIR = REPO_ROOT / "icons"
RULES_DIR = REPO_ROOT / "rules"

USER_AGENT = "anywhere-rules-auto/1.0 (+https://github.com)"

URLS = {
    "goog.json": "https://www.gstatic.com/ipranges/goog.json",
    "bm_google.list": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Surge/Google/Google.list",
    "bm_youtube.list": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Surge/YouTube/YouTube.list",
    "bm_gemini.list": "https://raw.githubusercontent.com/blackmatrix7/ios_rule_script/master/rule/Surge/Gemini/Gemini.list",
    "aw_google.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/Google.arrs",
    "aw_reject.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/Reject.arrs",
    "aw_ads.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/Ads_AWAvenue.arrs",
    "aw_ai.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/AI.arrs",
    "aw_lan.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/Lan.arrs",
    "aw_telegram.arrs": "https://raw.githubusercontent.com/chikacya/anywhere-rules/main/rules/common/Telegram.arrs",
    "adguard_dns.txt": "https://adguardteam.github.io/AdGuardSDNSFilter/Filters/filter.txt",
    "tg_cidr.txt": "https://core.telegram.org/resources/cidr.txt",
    "ru_v4.cidr": "https://www.ipdeny.com/ipblocks/data/aggregated/ru-aggregated.zone",
    "ru_v6.cidr": "https://www.ipdeny.com/ipv6/ipaddresses/aggregated/ru-aggregated.zone",
}

GOOGLE_EXTRA_SUFFIXES = [
    "antigravity.google",
    "antigravity.com",
    "notebooklm.google",
    "notebooklm.google.com",
    "aistudio.google.com",
    "gemini.google",
    "gemini.google.com",
    "labs.google",
    "labs.google.com",
    "jules.google",
    "ai.google",
    "ai.google.dev",
    "deepmind.google",
    "deepmind.com",
    "firebase.studio",
    "idx.dev",
    "goog",
    "goo.gle",
    "google.dev",
    "web.dev",
    "flutter.dev",
    "dart.dev",
    "go.dev",
    "golang.org",
    "tensorflow.org",
    "kaggle.com",
    "colab.research.google.com",
    "cloud.google.com",
    "console.cloud.google.com",
    "cloudfunctions.net",
    "run.app",
    "web.app",
    "firebaseapp.com",
    "firebaseio.com",
    "appspot.com",
    "googleusercontent.com",
    "googleapis.com",
    "gstatic.com",
    "withgoogle.com",
    "googlevideo.com",
    "youtube.com",
    "youtu.be",
    "yt.be",
    "ytimg.com",
    "ggpht.com",
]

RU_DIRECT_SUFFIXES = [
    # Russian TLDs
    "ru",
    "su",
    "xn--p1ai",  # .рф
    "xn--p1acf",  # .рус
    "xn--80adxhks",  # .москва
    "moscow",
    "tatar",
    # Major RU services & CDNs on non-.ru domains
    "vk.com",
    "vk.me",
    "mvk.com",
    "userapi.com",
    "vk-cdn.net",
    "vkuservideo.net",
    "vkuseraudio.net",
    "vkuserlive.net",
    "vkuserphoto.net",
    "mycdn.me",
    "ok.me",
    "yastatic.net",
    "yandex.com",
    "yandex.net",
    "yandex.by",
    "yandex.kz",
    "yandex.org",
    "ya.cc",
    "ozon.com",
    "ozonusercontent.com",
    "wbstatic.net",
    "wildberries.eu",
    "avito.st",
    "2gis.com",
    "2gis.kz",
    "2gis.by",
    "sberbank.com",
    "tinkoff.com",
    "tbank.com",
    "alfabank.com",
    "gosuslugi.com",
    "rutube.tv",
    "kinopoisk.net",
    "habr.com",
    "habrastorage.org",
    "kaspersky.com",
    "drweb.com",
    "gismeteo.com",
    "gismeteo.net",
    "pikabu.org",
    "cdek.com",
    "pochta.com",
]

AI_EXTRA_SUFFIXES = [
    "openai.com",
    "chatgpt.com",
    "oaistatic.com",
    "oaiusercontent.com",
    "anthropic.com",
    "claude.ai",
    "claude.com",
    "perplexity.ai",
    "pplx.ai",
    "cursor.sh",
    "cursor.com",
    "cursor-cdn.com",
    "x.ai",
    "grok.com",
    "midjourney.com",
    "huggingface.co",
    "hf.co",
    "mistral.ai",
    "poe.com",
    "deepseek.com",
    "githubcopilot.com",
    "copilot.github.com",
    "windsurf.com",
    "codeium.com",
    "suno.com",
    "suno.ai",
    "elevenlabs.io",
    "runwayml.com",
    "sora.com",
    "notebooklm.google",
    "notebooklm.google.com",
    "antigravity.google",
    "antigravity.com",
    "gemini.google",
    "gemini.google.com",
    "aistudio.google.com",
    "deepmind.google",
    "deepmind.com",
]

ADGUARD_RU_AND_GLOBAL_RE = re.compile(
    r"(\.(ru|su|by|kz)$|"
    r"(yandex|adfox|mytarget|vk\.com|mail\.ru|rambler|sape|begun|mgid|marketgid|"
    r"directadvert|rtb|adriver|admixer|appsflyer|adjust\.com|doubleclick|"
    r"googlesyndication|googleadservices|adservice\.google|app-measurement|"
    r"branch\.io|unityads|applovin|vungle|ironsrc|inmobi|mopub|chartboost|"
    r"tapjoy|flurry|crashlytics|bugsnag|amplitude|mixpanel|segment\.io|"
    r"hotjar|clarity\.ms|iadsdk\.apple))"
)


def fetch_text(name: str, cache_dir: Path | None) -> str:
    if cache_dir is not None:
        cached = cache_dir / name
        if cached.is_file():
            return cached.read_text(encoding="utf-8", errors="replace")

    url = URLS[name]
    last_err: Exception | None = None
    for attempt in range(1, 4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = resp.read().decode("utf-8", errors="replace")
            if cache_dir is not None:
                cache_dir.mkdir(parents=True, exist_ok=True)
                (cache_dir / name).write_text(data, encoding="utf-8")
            return data
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            time.sleep(attempt * 2)
    raise RuntimeError(f"Failed to download {name} from {url}: {last_err}")


def read_icon_lines(icon_name: str) -> list[str]:
    path = ICONS_DIR / f"{icon_name}.txt"
    if not path.is_file():
        return []
    return [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if re.match(r"^icon-(light|dark)\s*=", line.strip())
    ]


def collapse_subdomains(domains: Iterable[str]) -> list[str]:
    cleaned = {d.strip().lower().lstrip(".") for d in domains if d and d.strip()}
    result = []
    for d in cleaned:
        parts = d.split(".")
        covered = any(".".join(parts[i:]) in cleaned for i in range(1, len(parts)))
        if not covered:
            result.append(d)
    return sorted(result)


def collapse_cidrs(cidrs: Iterable[str]) -> tuple[list[str], list[str]]:
    v4_nets: list[ipaddress.IPv4Network] = []
    v6_nets: list[ipaddress.IPv6Network] = []
    for raw in cidrs:
        item = raw.strip()
        if not item or item.startswith("#"):
            continue
        try:
            net = ipaddress.ip_network(item, strict=False)
        except ValueError:
            continue
        if isinstance(net, ipaddress.IPv4Network):
            v4_nets.append(net)
        else:
            v6_nets.append(net)
    v4_collapsed = [str(n) for n in ipaddress.collapse_addresses(v4_nets)]
    v6_collapsed = [str(n) for n in ipaddress.collapse_addresses(v6_nets)]
    return v4_collapsed, v6_collapsed


def parse_surge_list(text: str) -> tuple[set[str], set[str], set[str]]:
    suffixes: set[str] = set()
    keywords: set[str] = set()
    cidrs: set[str] = set()
    for line in text.splitlines():
        t = line.strip()
        if not t or t.startswith("#") or t.startswith("//"):
            continue
        parts = [p.strip() for p in t.split(",")]
        if len(parts) < 2:
            continue
        rtype, val = parts[0].upper(), parts[1].lower()
        if rtype in ("DOMAIN", "DOMAIN-SUFFIX"):
            suffixes.add(val)
        elif rtype == "DOMAIN-KEYWORD":
            keywords.add(val)
        elif rtype in ("IP-CIDR", "IP-CIDR6"):
            cidrs.add(val)
    return suffixes, keywords, cidrs


def parse_arrs(text: str) -> tuple[set[str], set[str], set[str]]:
    suffixes: set[str] = set()
    keywords: set[str] = set()
    cidrs: set[str] = set()
    for line in text.splitlines():
        t = line.strip()
        if not t or t.startswith("#") or t.startswith("//"):
            continue
        m = re.match(r"^([0-3]),\s*(.+)$", t)
        if not m:
            continue
        code, val = m.group(1), m.group(2).strip()
        if code in ("0", "1"):
            cidrs.add(val)
        elif code == "2":
            suffixes.add(val.lower())
        elif code == "3":
            keywords.add(val.lower())
    return suffixes, keywords, cidrs


def write_arrs(
    filename: str,
    name: str,
    routing: int,
    icon_name: str,
    comments: list[str],
    keywords: Iterable[str] = (),
    suffixes: Iterable[str] = (),
    v4: Iterable[str] = (),
    v6: Iterable[str] = (),
) -> tuple[Path, int]:
    kw_list = sorted({k.strip().lower() for k in keywords if k.strip()})
    sf_list = sorted({s.strip().lower() for s in suffixes if s.strip()})
    v4_list = list(v4)
    v6_list = list(v6)

    lines: list[str] = [f"# {c}" for c in comments]
    lines.append(f"name = {name}")
    lines.extend(read_icon_lines(icon_name))
    lines.append("# routing: 0 Default, 1 Direct, 2 Reject (applied on first import only)")
    lines.append(f"routing = {routing}")

    if kw_list:
        lines.append("")
        lines.append(f"# Domain Keywords ({len(kw_list)})")
        lines.extend(f"3, {k}" for k in kw_list)
    if sf_list:
        lines.append("")
        lines.append(f"# Domain Suffixes ({len(sf_list)})")
        lines.extend(f"2, {s}" for s in sf_list)
    if v4_list:
        lines.append("")
        lines.append(f"# IPv4 CIDR ({len(v4_list)})")
        lines.extend(f"0, {ip}" for ip in v4_list)
    if v6_list:
        lines.append("")
        lines.append(f"# IPv6 CIDR ({len(v6_list)})")
        lines.extend(f"1, {ip}" for ip in v6_list)

    RULES_DIR.mkdir(parents=True, exist_ok=True)
    out = RULES_DIR / filename
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    total = len(kw_list) + len(sf_list) + len(v4_list) + len(v6_list)
    return out, total


def build_google(cache_dir: Path | None, stamp: str) -> None:
    goog_data = json.loads(fetch_text("goog.json", cache_dir))
    cidrs: list[str] = []
    for p in goog_data.get("prefixes", []):
        if "ipv4Prefix" in p:
            cidrs.append(p["ipv4Prefix"])
        if "ipv6Prefix" in p:
            cidrs.append(p["ipv6Prefix"])
    v4, v6 = collapse_cidrs(cidrs)

    suffixes: set[str] = set(GOOGLE_EXTRA_SUFFIXES)
    keywords: set[str] = set()
    for src in ("bm_google.list", "bm_youtube.list", "bm_gemini.list"):
        s, k, _ = parse_surge_list(fetch_text(src, cache_dir))
        suffixes.update(s)
        keywords.update(k)
    s, k, _ = parse_arrs(fetch_text("aw_google.arrs", cache_dir))
    suffixes.update(s)
    keywords.update(k)

    out, total = write_arrs(
        filename="google.arrs",
        name="Google",
        routing=0,
        icon_name="google",
        comments=[
            f"Google All Services & IP Ranges (updated {stamp})",
            f"IP source: gstatic.com/ipranges/goog.json ({goog_data.get('creationTime', 'n/a')})",
            "Includes Google, YouTube, Gemini, NotebookLM, Antigravity, Firebase Studio, Google Cloud",
        ],
        keywords=keywords,
        suffixes=suffixes,
        v4=v4,
        v6=v6,
    )
    print(f"[google.arrs] {total} rules -> {out}")


def build_adblock(cache_dir: Path | None, stamp: str) -> None:
    suffixes: set[str] = set()
    keywords: set[str] = set()
    cidrs: set[str] = set()

    for src in ("aw_reject.arrs", "aw_ads.arrs"):
        s, k, c = parse_arrs(fetch_text(src, cache_dir))
        suffixes.update(s)
        keywords.update(k)
        cidrs.update(c)

    ag_text = fetch_text("adguard_dns.txt", cache_dir)
    allow: set[str] = set()
    for line in ag_text.splitlines():
        m = re.match(r"^@@\|\|([a-z0-9.-]+)\^", line.strip(), re.IGNORECASE)
        if m:
            allow.add(m.group(1).lower())
    for line in ag_text.splitlines():
        m = re.match(r"^\|\|([a-z0-9.-]+)\^$", line.strip(), re.IGNORECASE)
        if not m:
            continue
        dom = m.group(1).lower()
        if dom in allow:
            continue
        if ADGUARD_RU_AND_GLOBAL_RE.search(dom):
            suffixes.add(dom)

    suffixes -= allow
    collapsed_suffixes = collapse_subdomains(suffixes)
    v4, v6 = collapse_cidrs(cidrs)

    out, total = write_arrs(
        filename="adblock.arrs",
        name="AdBlock",
        routing=2,
        icon_name="adblock",
        comments=[
            f"AdBlock & Anti-Tracking (updated {stamp})",
            "Sources: anywhere-rules (Reject + AWAvenue Ads) + AdGuard DNS Filter (RU + Global Mobile Ads)",
            "Deduplicated and subdomain-collapsed for minimal mobile RAM/CPU usage",
        ],
        keywords=keywords,
        suffixes=collapsed_suffixes,
        v4=v4,
        v6=v6,
    )
    print(f"[adblock.arrs] {total} rules -> {out}")


def build_ru_direct(cache_dir: Path | None, stamp: str) -> None:
    ru_v4_text = fetch_text("ru_v4.cidr", cache_dir)
    ru_v6_text = fetch_text("ru_v6.cidr", cache_dir)
    v4, v6 = collapse_cidrs(ru_v4_text.splitlines() + ru_v6_text.splitlines())

    out, total = write_arrs(
        filename="ru-direct.arrs",
        name="RU Direct",
        routing=1,
        icon_name="ru-direct",
        comments=[
            f"Russian Domains & IP Ranges - Direct (updated {stamp})",
            "IP sources: ipdeny.com aggregated RU IPv4 & IPv6 zones",
            "Domain rules: .ru, .su, .рф + major RU services/CDNs on non-.ru domains",
        ],
        suffixes=collapse_subdomains(RU_DIRECT_SUFFIXES),
        v4=v4,
        v6=v6,
    )
    print(f"[ru-direct.arrs] {total} rules -> {out}")


def build_lan(cache_dir: Path | None, stamp: str) -> None:
    s, k, c = parse_arrs(fetch_text("aw_lan.arrs", cache_dir))
    s.update(["local", "lan", "localhost", "home.arpa", "localdomain"])
    c.update(
        [
            "10.0.0.0/8",
            "100.64.0.0/10",
            "127.0.0.0/8",
            "169.254.0.0/16",
            "172.16.0.0/12",
            "192.168.0.0/16",
            "::1/128",
            "fc00::/7",
            "fe80::/10",
        ]
    )
    v4, v6 = collapse_cidrs(c)

    out, total = write_arrs(
        filename="lan.arrs",
        name="LAN",
        routing=1,
        icon_name="lan",
        comments=[
            f"Local Network & Private Addresses - Direct (updated {stamp})",
            "RFC1918 / RFC6598 / IPv6 ULA & link-local + local mDNS domains",
        ],
        keywords=k,
        suffixes=collapse_subdomains(s),
        v4=v4,
        v6=v6,
    )
    print(f"[lan.arrs] {total} rules -> {out}")


def build_telegram(cache_dir: Path | None, stamp: str) -> None:
    s, k, c = parse_arrs(fetch_text("aw_telegram.arrs", cache_dir))
    c.update(fetch_text("tg_cidr.txt", cache_dir).splitlines())
    s.update(
        [
            "t.me",
            "telegram.org",
            "telegram.me",
            "tdesktop.com",
            "telegra.ph",
            "telesco.pe",
            "tg.dev",
            "tx.me",
            "cdn-telegram.org",
            "comments.app",
            "contest.com",
            "fragment.com",
            "graph.org",
            "quiz.directory",
            "stel.com",
        ]
    )
    v4, v6 = collapse_cidrs(c)

    out, total = write_arrs(
        filename="telegram.arrs",
        name="Telegram",
        routing=0,
        icon_name="telegram",
        comments=[
            f"Telegram Domains & Official DC IP Ranges (updated {stamp})",
            "IP source: core.telegram.org/resources/cidr.txt + anywhere-rules/Telegram.arrs",
        ],
        keywords=k,
        suffixes=collapse_subdomains(s),
        v4=v4,
        v6=v6,
    )
    print(f"[telegram.arrs] {total} rules -> {out}")


def build_ai(cache_dir: Path | None, stamp: str) -> None:
    s, k, c = parse_arrs(fetch_text("aw_ai.arrs", cache_dir))
    s.update(AI_EXTRA_SUFFIXES)
    v4, v6 = collapse_cidrs(c)

    out, total = write_arrs(
        filename="ai.arrs",
        name="AI",
        routing=0,
        icon_name="ai",
        comments=[
            f"AI Services (updated {stamp})",
            "Includes OpenAI/ChatGPT, Claude, Gemini, NotebookLM, Antigravity, Perplexity, Cursor, Grok, Midjourney, Copilot, etc.",
        ],
        keywords=k,
        suffixes=collapse_subdomains(s),
        v4=v4,
        v6=v6,
    )
    print(f"[ai.arrs] {total} rules -> {out}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build Anywhere .arrs rule sets")
    parser.add_argument(
        "--cache-dir",
        type=Path,
        default=None,
        help="Optional directory with pre-downloaded source files",
    )
    args = parser.parse_args()

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    build_google(args.cache_dir, stamp)
    build_adblock(args.cache_dir, stamp)
    build_ru_direct(args.cache_dir, stamp)
    build_lan(args.cache_dir, stamp)
    build_telegram(args.cache_dir, stamp)
    build_ai(args.cache_dir, stamp)
    return 0


if __name__ == "__main__":
    sys.exit(main())
