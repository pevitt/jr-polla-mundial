# Polla Mundial

Polla deportiva para el Mundial donde los usuarios acumulan puntajes a través de Telegram. Los usuarios hacen sus predicciones de partidos y el bot de Telegram notifica resultados y rankings.

## Stack

- **Framework**: Django + Django REST Framework
- **Auth**: API Key (`djangorestframework-api-key`)
- **Database**: SQLite
- **Runtime**: Docker (docker-compose)
- **Integrations**: Telegram (bot para notificaciones y consultas de puntaje)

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
make up             # start services
make down           # stop services
make logs           # follow web logs
make migrate        # run migrations
make makemigrations app=<name>  # create migration for an app
make test           # run pytest
make lint           # run flake8
make shell          # Django shell
make superuser      # create admin user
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

## Apps

> Apps are listed here as they are created.

## Project-level Notes

> Add notes here as the project evolves: key decisions, gotchas, non-obvious behavior.
