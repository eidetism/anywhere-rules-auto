# Anywhere Auto-Updating Routing Rules (`.arrs`)

Автообновляемый набор правил маршрутизации (`.arrs`) для клиента **Anywhere** (iOS / iPadOS / macOS / tvOS).

GitHub Actions ежедневно в `04:00 UTC` (`07:00 МСК`) запускает `scripts/build_rules.py`, скачивает свежие списки доменов и IP-подсетей из официальных источников, схлопывает дубликаты и коммитит обновления. Anywhere подтягивает свежие правила автоматически по HTTPS-подписке.

## Наборы правил

| Файл | Назначение | Стартовый `routing` | Источники |
| --- | --- | --- | --- |
| `rules/adblock.arrs` | Блокировка рекламы и трекеров (Global + RU) | `2` (Reject) | `anywhere-rules` (`Reject` + `AWAvenue`), `AdGuard DNS Filter` |
| `rules/google.arrs` | Все сервисы Google + YouTube + Gemini + NotebookLM + Antigravity | `0` (Default) | `gstatic.com/ipranges/goog.json`, `blackmatrix7`, `anywhere-rules` |
| `rules/ai.arrs` | AI-сервисы (OpenAI, Claude, Gemini, Perplexity, Cursor, Grok и др.) | `0` (Default) | `anywhere-rules` (`AI`) + актуальные AI-домены |
| `rules/ru-direct.arrs` | Российские домены и IP-подсети | `1` (Direct) | `.ru` / `.рф` / `.su`, сервисы/CDN, `ipdeny.com` RU IPv4 & IPv6 |

## Рекомендуемый порядок правил в Anywhere (сверху вниз)

1. **AdBlock** (`Reject`) — должен стоять выше `Google` и `RU Direct`, чтобы рекламные домены Google/Яндекс/VK блокировались до срабатывания общих правил.
2. **Google** (`Proxy` / нужный узел)
3. **AI** (`Proxy` / нужный узел)
4. **RU Direct** (`Direct`) — российские сайты, банки и Госуслуги напрямую.

## Ссылки для подписки в Anywhere

- `https://raw.githubusercontent.com/eidetism/anywhere-rules-auto/main/rules/adblock.arrs`
- `https://raw.githubusercontent.com/eidetism/anywhere-rules-auto/main/rules/google.arrs`
- `https://raw.githubusercontent.com/eidetism/anywhere-rules-auto/main/rules/ai.arrs`
- `https://raw.githubusercontent.com/eidetism/anywhere-rules-auto/main/rules/ru-direct.arrs`

## Ручной запуск обновления

- На GitHub: вкладка **Actions → Update Anywhere Rules → Run workflow**.
- Локально: `python3 scripts/build_rules.py`
