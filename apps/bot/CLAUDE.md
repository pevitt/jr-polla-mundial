# Bot

Telegram webhook handler for the Mundial 2026 polla. Receives updates from Telegram, dispatches to command handlers, and sends formatted replies back.

## Architecture

No models or DB access in this app. The bot layer is analogous to views — it parses input, calls services from other apps, and formats responses.

```
apps/bot/
├── handlers.py     — one function per command, called by views.py
├── views.py        — webhook endpoint (csrf_exempt POST)
└── urls.py         — path("bot/webhook/")
```

## Commands

| Command | Description |
|---------|-------------|
| `/start` | Show welcome or Telegram ID for unregistered users |
| `/partidos` | List next 10 matches open for prediction (ID + datetime in COT) |
| `/pronostico <id> <local> <visitante>` | Submit match score prediction |
| `/campeon <equipo>` | Submit champion prediction |
| `/goleador <jugador>` | Submit top scorer prediction |
| `/posiciones` | Show leaderboard sorted by total_points desc |
| `/mispronosticos` | List own match and tournament predictions with points |

## Webhook URL

`POST /bot/webhook/`

Register with Telegram using the management command:
```bash
python manage.py set_telegram_webhook https://myapp.fly.dev
```

## Security

Validates `X-Telegram-Bot-Api-Secret-Token` header when `TELEGRAM_WEBHOOK_SECRET` is set. Always returns 200 OK to Telegram to prevent retries.

## Notes

- Match identification in commands uses `external_id` (from football-data.org — a short numeric string).
- Datetimes are displayed in `America/Bogota` (COT, UTC-5).
- Flag emojis are generated from `home_team_code`/`away_team_code` using Unicode Regional Indicator chars.
- `parse_mode="HTML"` is used in all messages. Use `&lt;` / `&gt;` for literal angle brackets in text.

## Dependencies

- `apps.participants` — participant lookup by telegram_id, rankings
- `apps.tournament` — match listing and lookup
- `apps.predictions` — prediction submission
- `utils.integrations.telegram.client` — send messages, register webhook
