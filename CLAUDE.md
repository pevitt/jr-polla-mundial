# Polla Mundial

Polla deportiva para el Mundial donde los usuarios acumulan puntajes a través de Telegram. Los usuarios hacen sus predicciones de partidos y el bot de Telegram notifica resultados y rankings.

## Stack

- **Framework**: Django + Django REST Framework
- **Auth**: API Key (`djangorestframework-api-key`)
- **Database**: SQLite
- **Runtime**: Docker (docker-compose)
- **Integrations**: Telegram (bot para notificaciones y consultas de puntaje), football-data.org (importación de partidos y resultados)

## Architecture

Layered architecture — strict separation between layers:

- `utils/` — shared base classes (BaseModelUUID, BaseModelInt, BaseSelector, BaseService, BaseAPIException) + integrations clients
- `apps/<app>/models.py` — data definition, always extends a base model
- `apps/<app>/selectors.py` — all DB access, extends BaseSelector
- `apps/<app>/services.py` — business logic, calls selectors, raises exceptions
- `apps/<app>/views.py` — thin: deserialize → call service → serialize → respond
- `apps/<app>/exceptions.py` — app-specific ErrorCode enum + Exception class

## Error Code Prefixes

| Prefix | App |
|--------|-----|
| G | General (utils/exceptions/codes.py) |
| T | tournament |
| P | participants |
| PR | predictions |

> Add a row per app as they are created with /new-app.

## Documentation

- [PRD](docs/PRD.md) — product requirements and implementation plan

## Development Workflow

1. Requirements defined in `docs/PRD.md` (run `/new-prd` to generate it)
2. Ask Claude to analyze the PRD and propose an implementation plan
3. Approve the plan, then Claude builds it with `/new-app` module by module
4. Each app follows the layered pattern above

## Rules

Read and apply these rules in the situations described:

- [Layered Architecture](.claude/rules/layered-architecture.md) — apply whenever creating or modifying models, selectors, services, views, or exceptions
- [Post-Implementation](.claude/rules/post-implementation.md) — apply after every implementation (new feature, bug fix, refactor) before declaring the work done
- [Commit Workflow](.claude/rules/commit-workflow.md) — apply before every `git commit`

## Common Commands

```bash
make up                      # start services
make down                    # stop services
make logs                    # follow web logs
make migrate                 # run migrations
make makemigrations app=<name>  # create migration for an app
make test                    # run pytest
make lint                    # run flake8
make shell                   # Django shell
make superuser               # create admin user
make import-matches          # import World Cup matches from football-data.org
```

## Local Development (without Docker)

```bash
# Activate virtualenv
source .venv/bin/activate

# Create .env from example
cp .env.example .env
# Edit .env and set SECRET_KEY and TELEGRAM_BOT_TOKEN

# Run migrations
python manage.py migrate

# Start dev server
python manage.py runserver
```

## Deployment (Fly.io)

App: `jr-polla-mundial` — https://jr-polla-mundial.fly.dev  
Region: `gru` (São Paulo)  
Database: SQLite on persistent volume `/data/db.sqlite3`  
Settings module: `config.settings.production`

### First-time setup

```bash
# 1. Login
fly auth login

# 2. Create the app (skip if already exists)
fly launch --no-deploy
# Name: jr-polla-mundial | Region: gru | No to overwrite fly.toml

# 3. Set secrets
fly secrets set SECRET_KEY="..."
fly secrets set TELEGRAM_BOT_TOKEN="..."
fly secrets set TELEGRAM_WEBHOOK_SECRET="..."
fly secrets set FOOTBALL_DATA_API_KEY="..."
fly secrets set ALLOWED_HOSTS="jr-polla-mundial.fly.dev"

# 4. Build and deploy
fly auth docker
docker buildx build --platform linux/amd64 --push -t registry.fly.io/jr-polla-mundial:latest .
fly deploy --image registry.fly.io/jr-polla-mundial:latest

# 5. Upload local database (has imported matches, superuser, etc.)
fly sftp shell
# inside SFTP shell:
#   put db.sqlite3 /data/db.sqlite3
#   exit

# 6. Register Telegram webhook
fly ssh console -C "python manage.py set_telegram_webhook https://jr-polla-mundial.fly.dev"
```

### Subsequent deploys

```bash
fly auth docker
docker buildx build --platform linux/amd64 --push -t registry.fly.io/jr-polla-mundial:latest .
fly deploy --image registry.fly.io/jr-polla-mundial:latest
```

### Useful Fly commands

```bash
fly logs                          # tail production logs
fly ssh console                   # open shell on the running machine
fly ssh console -C "python manage.py migrate"
fly ssh console -C "python manage.py import_matches"
fly ssh console -C "python manage.py set_telegram_webhook https://jr-polla-mundial.fly.dev"
fly secrets list                  # list configured secrets
fly volumes list                  # check SQLite volume
```

### Tournament operations (run on production)

```bash
# Import/refresh matches from football-data.org
fly ssh console -C "python manage.py import_matches"

# After tournament ends: set champion + top scorer in admin, then recalculate points
# Admin → Predictions → MatchPrediction → action "Recalculate ALL points"
```

## Apps

| App | Description | Docs |
|-----|-------------|------|
| `apps.tournament` | World Cup matches and tournament configuration (TournamentConfig singleton, Match) | [CLAUDE.md](apps/tournament/CLAUDE.md) |
| `apps.participants` | Pre-registered participants linked to auth.User, Telegram ID and cached points | [CLAUDE.md](apps/participants/CLAUDE.md) |
| `apps.predictions` | Match and tournament predictions, point scoring and recalculation | [CLAUDE.md](apps/predictions/CLAUDE.md) |
| `apps.bot` | Telegram webhook handler — command dispatch and formatted bot replies | [CLAUDE.md](apps/bot/CLAUDE.md) |

## Project-level Notes

> Add notes here as the project evolves: key decisions, gotchas, non-obvious behavior.
