# PRD: Polla Mundial 2026

**Status**: Draft  
**Date**: 2026-05-16  
**Project**: jr-polla-mundial

---

## Overview

Plataforma ligera de pronósticos deportivos para el Mundial 2026, orientada a un grupo cerrado de hasta 20 participantes. Los participantes interactúan exclusivamente vía bot de Telegram, mientras el administrador gestiona el torneo desde Django Admin. El sistema calcula y acumula puntajes automáticamente al registrar resultados oficiales obtenidos de una API de fútbol externa.

## Problem Statement

Sin esta plataforma, el grupo debe llevar manualmente una planilla de pronósticos y puntajes, lo que es propenso a errores, poco transparente y no escala bien. El sistema automatiza la carga de partidos, el cierre de pronósticos, el cálculo de puntos y la comunicación de rankings vía Telegram.

## Users & Roles

| Role | Description |
|------|-------------|
| Administrador | Gestiona participantes, importa partidos, actualiza resultados y recalcula puntajes desde Django Admin |
| Participante | Usuario preregistrado que ingresa pronósticos y consulta rankings vía bot de Telegram |

---

## User Stories

- As a **Participante**, I want to register my match score prediction via Telegram so that I can compete for points.
- As a **Participante**, I want the bot to prevent me from submitting predictions after the cutoff so that late entries are not accepted.
- As a **Participante**, I want to declare a champion and top scorer via Telegram before a fixed deadline so that I can earn bonus points.
- As a **Participante**, I want to check the standings table via Telegram so that I know where I rank.
- As a **Participante**, I want to see my own predictions and earned points via Telegram so that I can track my performance.
- As an **Administrador**, I want to import all tournament matches from an external football API so that I don't have to enter them manually.
- As an **Administrador**, I want to trigger a result update from Django Admin so that points are recalculated automatically after matches end.
- As an **Administrador**, I want to recalculate all points from scratch so that I can correct errors without data inconsistencies.
- As an **Administrador**, I want to register participants in advance so that only authorized users can use the bot.

---

## Functional Requirements

### Participant Management
- [ ] Admin can create, edit, and deactivate participants from Django Admin
- [ ] Each participant is linked to a Telegram user ID (set on first bot interaction)
- [ ] Bot validates Telegram user against registered participants; rejects unknown users

### Match Management
- [ ] Admin can import matches from external football API via a Django Admin action
- [ ] Matches store: home team, away team, match datetime, group/stage, status (scheduled / in_progress / finished), and official result (home_score, away_score)
- [ ] Matches with status `finished` are locked for new predictions

### Predictions
- [ ] Each participant can submit a score prediction per match (home_score, away_score)
- [ ] Prediction cutoff is 1 hour before match kick-off; submissions after cutoff are silently rejected with an informative message
- [ ] A participant who misses the cutoff earns 0 points for that match
- [ ] Participants can update their prediction before the cutoff
- [ ] Each participant can declare one champion (text) before a configurable global deadline
- [ ] Each participant can declare one top scorer (text) before the same configurable global deadline
- [ ] Champion and top scorer predictions are locked after their deadline

### Scoring
- [ ] 3 points for exact score prediction
- [ ] 1 point for correct winner or correct draw result (without exact score)
- [ ] 0 points for missing prediction or wrong outcome
- [ ] 7 points for correct champion prediction
- [ ] 7 points for correct top scorer prediction
- [ ] All point values are configurable via environment variables
- [ ] Points are calculated and stored per prediction when a match result is recorded

### Result Update (Admin Action)
- [ ] Django Admin action "Update today's results" fetches results from external API and stores them
- [ ] After each result is stored, the system calculates and saves points for all predictions of that match
- [ ] Django Admin action "Recalculate all points" wipes all earned points and recalculates from scratch

### Standings & Rankings
- [ ] Telegram command `/posiciones` returns the full standings table sorted by total points
- [ ] Telegram command `/mis-pronosticos` returns the participant's predictions with points earned per match

---

## Data Models

> These map directly to Django apps. Use this section to plan `/new-app` calls.

### App: `tournament`

#### Match
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| external_id | CharField | ID from external football API |
| home_team | CharField | Home team name |
| home_team_code | CharField (2) | ISO 3166-1 alpha-2 country code (e.g. "BR") — used to render flag emoji in Telegram |
| away_team | CharField | Away team name |
| away_team_code | CharField (2) | ISO 3166-1 alpha-2 country code (e.g. "AR") — used to render flag emoji in Telegram |
| match_datetime | DateTimeField | Kick-off time (UTC) |
| stage | CharField | Group stage, Round of 16, etc. |
| status | CharField | scheduled / in_progress / finished |
| home_score | IntegerField (nullable) | Official home goals |
| away_score | IntegerField (nullable) | Official away goals |
| created_at | DateTimeField | Auto |
| updated_at | DateTimeField | Auto |

#### TournamentConfig
> Singleton — only one record exists. Created by the admin from Django Admin. Stores global tournament settings and official results used for scoring.

| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| prediction_deadline | DateTimeField | Cutoff for champion and top scorer predictions (UTC) |
| champion | CharField (nullable) | Official champion — set by admin after the final |
| top_scorer | CharField (nullable) | Official top scorer — set by admin after the tournament |
| created_at | DateTimeField | Auto |
| updated_at | DateTimeField | Auto |

**Constraint:** enforced at the model level — `save()` raises an error if a second record is attempted.

### App: `participants`

> The admin creates a Django `auth.User` for each participant. `Participant` is a OneToOne profile that extends it with Telegram and scoring data.

#### Participant
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| user | OneToOneField → auth.User | Django user account (admin creates this) |
| telegram_id | BigIntegerField (nullable, unique) | Linked on first `/start` bot interaction |
| is_active | BooleanField | Whether the participant can use the bot |
| total_points | IntegerField (default 0) | Cached sum of all earned points; updated by recalculation action |
| created_at | DateTimeField | Auto |
| updated_at | DateTimeField | Auto |

### App: `predictions`

#### MatchPrediction
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| participant | FK → Participant | Owner |
| match | FK → Match | Target match |
| home_score | IntegerField | Predicted home goals |
| away_score | IntegerField | Predicted away goals |
| points_earned | IntegerField (default 0) | Points awarded after result |
| created_at | DateTimeField | Auto |
| updated_at | DateTimeField | Auto |

**Constraint:** unique together `(participant, match)`

#### TournamentPrediction
| Field | Type | Description |
|-------|------|-------------|
| id | UUID | Primary key |
| participant | FK → Participant (unique) | One per participant |
| champion | CharField | Predicted champion (free text) |
| top_scorer | CharField | Predicted top scorer (free text) |
| champion_points | IntegerField (default 0) | Points awarded for champion |
| top_scorer_points | IntegerField (default 0) | Points awarded for top scorer |
| created_at | DateTimeField | Auto |
| updated_at | DateTimeField | Auto |

---

## API Endpoints

> This project uses **Django Admin** as the management interface and **Telegram bot** as the participant interface. No REST API endpoints are exposed to end users. The DRF layer may be used internally for future extensions.

| Interface | Action | Description |
|-----------|--------|-------------|
| Django Admin | Import matches | Calls external football API, stores matches |
| Django Admin | Update today's results | Fetches results, triggers point calculation |
| Django Admin | Recalculate all points | Wipes and recalculates all scores |
| Telegram Bot | `/start` | Validates user, links Telegram ID to participant |
| Telegram Bot | `/pronostico <match_id> <home> <away>` | Submit or update a match prediction |
| Telegram Bot | `/campeon <team>` | Declare champion prediction |
| Telegram Bot | `/goleador <name>` | Declare top scorer prediction |
| Telegram Bot | `/posiciones` | Show full standings table |
| Telegram Bot | `/mis-pronosticos` | Show participant's own predictions and points |
| Telegram Bot | `/partidos` | List upcoming matches with IDs |

---

## Non-functional Requirements

- **Scale**: supports up to 20 participants; no high-concurrency requirements
- **Deployment**: Fly.io with persistent SQLite volume
- **Security**: Telegram bot access restricted to preregistered Telegram IDs; Django Admin secured with superuser credentials; webhook endpoint validates Telegram secret token header
- **Configurability**: all point values and tournament prediction deadline configurable via environment variables (`POINTS_EXACT`, `POINTS_RESULT`, `POINTS_CHAMPION`, `POINTS_TOP_SCORER`, `TOURNAMENT_PREDICTION_DEADLINE`)
- **Timezone**: match datetimes stored as UTC in DB; displayed in `America/Bogota` (UTC-5) to participants via Telegram
- **Reliability**: point calculation is idempotent; recalculation action can be run multiple times safely

---

## Business Rules

- A prediction submitted after the 1-hour cutoff is rejected and earns 0 points (no stored record is created after cutoff).
- Champion and top scorer predictions are locked after `TOURNAMENT_PREDICTION_DEADLINE`; the bot must inform the participant when the deadline has passed.
- Top scorer and champion comparisons normalize both strings: lowercase, remove accents (unicode NFKD normalization), strip extra whitespace before comparing.
- A participant can only have one `TournamentPrediction` record; updates are allowed before the deadline.
- Recalculating points must be atomic: wipe all `points_earned` / `champion_points` / `top_scorer_points` fields first, then recompute sequentially, then update `Participant.total_points` for every participant.
- `Participant.total_points` is only updated by the recalculation action — it is never auto-updated on individual prediction saves.
- A match with `status = finished` and null scores is treated as not yet ready for point calculation.
- `Participant` is always created together with its linked `auth.User`; the admin creates the User and the `Participant` profile is created automatically via a signal or inline in Django Admin.
- `TournamentConfig` is a singleton: only one record is allowed. The bot reads `prediction_deadline` from it to enforce the cutoff. Champion and top scorer scoring only runs when those fields are non-null.
- The "Recalculate all points" action must read `TournamentConfig.champion` and `TournamentConfig.top_scorer` to score `TournamentPrediction` records; if either field is null, that bonus is skipped.

---

## Out of Scope (v1)

- Web frontend for participants
- Real-time match tracking or live score updates
- Push notifications for match start or result
- Group/phase-based bonus points
- Payment or prize management
- Multi-tournament support

---

## Decisions

| Topic | Decision |
|-------|----------|
| Football API | **football-data.org** — free tier, REST, covers FIFA World Cup tournaments |
| Top scorer comparison | **Automatic normalization** — lowercase + remove accents + strip whitespace on both sides before comparing |
| Telegram bot runtime | **Webhook** — Telegram pushes updates to the Fly.io public URL; bot endpoint registered as a Django view |
| Timezone | **America/Bogota (UTC-5)** — all match datetimes stored as UTC, displayed in Bogotá time to participants |

---

## Implementation Plan

> Suggested order of development based on dependencies.

1. `/new-app tournament` → models: `Match`, `TournamentConfig`; includes Django Admin registration and "Import matches" + "Update today's results" + "Recalculate all points" admin actions
2. `/new-app participants` → models: `Participant`; includes Django Admin registration
3. `/new-app predictions` → models: `MatchPrediction`, `TournamentPrediction`; includes scoring service and recalculation logic
4. Implement `football-data.org` client in `utils/integrations/football_data.py`
5. Wire Admin actions: import matches (calls football-data.org), update results, recalculate points
6. Implement Telegram webhook bot in `apps/bot/` — register webhook URL on Fly.io public domain; validate `X-Telegram-Bot-Api-Secret-Token` header
7. Wire Telegram commands: `/start`, `/partidos`, `/pronostico`, `/campeon`, `/goleador`, `/posiciones`, `/mis-pronosticos`
8. Write unit and integration tests per app
9. Configure deployment on Fly.io (Dockerfile, fly.toml, persistent SQLite volume, `TELEGRAM_WEBHOOK_URL` env var)
