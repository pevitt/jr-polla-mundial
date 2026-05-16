# jr-polla-mundial

Polla deportiva para el Mundial con integración de Telegram. Los usuarios acumulan puntajes según sus predicciones de partidos.

## Setup

### Requirements
- Python 3.12+
- Docker & Docker Compose (optional)

### Local development

```bash
# 1. Create and activate virtualenv
python3.12 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements/local.txt

# 3. Configure environment
cp .env.example .env
# Edit .env: set SECRET_KEY and TELEGRAM_BOT_TOKEN

# 4. Run migrations
python manage.py migrate

# 5. Start dev server
python manage.py runserver
```

### Docker

```bash
# Start all services
make up

# Run migrations
make migrate

# Follow logs
make logs

# Stop
make down
```

## Project structure

```
jr-polla-mundial/
├── apps/           # Django apps (created after PRD is approved)
├── config/         # Django settings and URL config
│   └── settings/
│       ├── base.py
│       ├── local.py
│       └── production.py
├── utils/          # Shared base classes and integrations
│   ├── models/
│   ├── selectors/
│   ├── services/
│   ├── exceptions/
│   └── integrations/
│       └── telegram/
├── docs/           # PRD and other documentation
└── requirements/   # Pinned dependencies
```

## Telegram Bot

Set `TELEGRAM_BOT_TOKEN` in your `.env` to connect the Telegram bot. Use `TelegramClient` from `utils/integrations/telegram/client.py` to send messages and manage the webhook.
