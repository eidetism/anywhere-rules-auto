# Anywhere Auto-Updating Routing Rules (`.arrs`)

Автообновляемый набор правил маршрутизации (`.arrs`) для клиента **Anywhere** (iOS / iPadOS / macOS / tvOS).

GitHub Actions ежедневно в `04:00 UTC` (`07:00 МСК`) запускает `scripts/build_rules.py`, скачивает свежие списки доменов и IP-подсетей из официальных источников, схлопывает дубликаты и коммитит обновления. Anywhere подтягивает свежие правила автоматически по HTTPS-подписке.

## Наборы правил

| Файл | Назначение | Стартовый `routing` | Источники |
| --- | --- | --- | --- |
| `rules/adblock.arrs` | Блокировка рекламы и трекеров (Global + RU) | `2` (Reject) | `anywhere-rules` (`Reject` + `AWAvenue`), `AdGuard DNS Filter` |
| `rules/lan.arrs` | Локальная сеть и частные адреса | `1` (Direct) | RFC1918 / RFC6598 / IPv6 ULA / `.local` |
| `rules/ru-direct.arrs` | Российские домены и IP-подсети | `1` (Direct) | `.ru` / `.рф` / `.su`, сервисы/CDN, `ipdeny.com` RU IPv4 & IPv6 |
| `rules/google.arrs` | Все сервисы Google + YouTube + Gemini + NotebookLM + Antigravity | `0` (Default) | `gstatic.com/ipranges/goog.json`, `blackmatrix7`, `anywhere-rules` |
| `rules/ai.arrs` | AI-сервисы (OpenAI, Claude, Gemini, Perplexity, Cursor, Grok и др.) | `0` (Default) | `anywhere-rules` (`AI`) + актуальные AI-домены |
| `rules/telegram.arrs` | Telegram (домены + официальные DC-подсети) | `0` (Default) | `core.telegram.org/resources/cidr.txt`, `anywhere-rules` |

## Рекомендуемый порядок правил в Anywhere (сверху вниз)

1. **AdBlock** (`Reject`) — должен стоять выше `Google` и `RU Direct`, чтобы рекламные домены Google/Яндекс/VK блокировались до срабатывания общих правил.
2. **LAN** (`Direct`) — локальные устройства всегда идут напрямую.
3. **Google** (`Proxy` / нужный узел)
4. **AI** (`Proxy` / нужный узел)
5. **Telegram** (`Proxy` / нужный узел)
6. **RU Direct** (`Direct`) — российские сайты, банки и Госуслуги напрямую.

## Как подключить автообновление

1. Создай новый репозиторий на GitHub (например, `anywhere-rules-auto`) и запушь этот проект:
   ```bash
   git remote add origin https://github.com/<ТВОЙ_НИК>/anywhere-rules-auto.git
   git branch -M main
   git push -u origin main
   ```
2. В настройках репозитория GitHub проверь: **Settings → Actions → General → Workflow permissions → Read and write permissions**.
3. В **Anywhere** добавь подписки на правила (Rule Set Subscription) по ссылкам вида:
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/adblock.arrs`
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/lan.arrs`
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/google.arrs`
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/ai.arrs`
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/telegram.arrs`
   - `https://raw.githubusercontent.com/<ТВОЙ_НИК>/anywhere-rules-auto/main/rules/ru-direct.arrs`

## Ручной запуск обновления

- На GitHub: вкладка **Actions → Update Anywhere Rules → Run workflow**.
- Локально: `python3 scripts/build_rules.py`
