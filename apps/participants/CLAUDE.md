# Participants

Manages the up-to-20 pre-registered participants of the Mundial 2026 polla. Each participant is a OneToOne profile on top of Django's `auth.User`. The admin creates the User and the Participant profile together via an inline in Django Admin. Participants interact exclusively via the Telegram bot.

## Models

### Participant (UUID ID)
Profile linked to `auth.User`. Stores the Telegram account ID (linked on first `/start`), active status, and cached total points updated by the recalculation action.

## Business Rules

- `Participant` is always created alongside its `auth.User` via the `ParticipantInline` in Django Admin.
- `telegram_id` is null until the participant sends `/start` to the bot for the first time.
- A `telegram_id` can only be linked to one participant — `link_telegram` raises `P04` if it's already taken.
- An inactive participant (`is_active=False`) cannot link a Telegram account and cannot use the bot.
- `total_points` is a cached field — only `ParticipantService.update_total_points()` should write to it. It is updated by the "Recalculate all points" admin action in the `predictions` app.

## Error Codes (`P` prefix)

| Code | HTTP | Description |
|------|------|-------------|
| P00 | 500 | Unexpected error |
| P01 | 404 | Participant not found |
| P02 | 400 | Error creating participant |
| P03 | 400 | Error updating participant |
| P04 | 409 | Telegram ID already linked to another participant |
| P05 | 403 | Participant is not active |

## API Endpoints

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /api/participants/ | List all (ordered by total_points desc) | API Key |
| GET | /api/participants/\<pk\>/ | Get by ID | API Key |
| PATCH | /api/participants/\<pk\>/ | Update | API Key |

## Dependencies

- `apps.predictions` — calls `ParticipantService.update_total_points()` during point recalculation.

## Notes

- Admin registers `User` with `ParticipantInline` — the default `UserAdmin` is unregistered and replaced with `UserWithParticipantAdmin`.
- `get_rankings()` returns active participants ordered by `total_points` descending — used by the Telegram bot for `/posiciones`.
