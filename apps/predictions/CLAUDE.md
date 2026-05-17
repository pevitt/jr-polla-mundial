# Predictions

Manages all participant predictions and scoring logic for the Mundial 2026 polla. Handles match score predictions (with 1-hour cutoff), champion/top scorer predictions (with configurable deadline), point calculation, and full recalculation from scratch.

## Models

### MatchPrediction (UUID ID)
One per (participant, match) pair. Stores the predicted score and points earned after the match finishes. `unique_together = (participant, match)`.

### TournamentPrediction (UUID ID)
OneToOne per participant. Stores the champion and top scorer predictions (free text) and the bonus points awarded after the tournament ends.

## Business Rules

- Match prediction cutoff is 1 hour before `match.match_datetime`. Submissions at or after cutoff raise `PR02`.
- A finished match raises `PR03` — no predictions accepted regardless of time.
- Existing predictions can be updated before the cutoff — `submit` upserts.
- Tournament predictions require `TournamentConfig` to exist (`PR06`) and the deadline not to have passed (`PR04`).
- Champion and top scorer comparisons normalize both strings: lowercase + NFKD accent removal + strip whitespace.
- `ScoringService.recalculate_all()` is the only entry point for updating points. It always resets everything first, then recomputes. It is idempotent.
- `Participant.total_points` is updated at the end of every `recalculate_all()` run via `ParticipantSelector.update()`.
- Point values are read from env vars at import time: `POINTS_EXACT` (default 3), `POINTS_RESULT` (default 1), `POINTS_CHAMPION` (default 7), `POINTS_TOP_SCORER` (default 7).

## Error Codes (`PR` prefix)

| Code | HTTP | Description |
|------|------|-------------|
| PR00 | 500 | Unexpected error |
| PR01 | 404 | Match prediction not found |
| PR02 | 400 | Prediction cutoff passed |
| PR03 | 400 | Match already finished |
| PR04 | 400 | Tournament prediction deadline passed |
| PR05 | 404 | Tournament prediction not found |
| PR06 | 503 | Tournament config not set up |

## API Endpoints

| Method | Path | Description | Auth |
|--------|------|-------------|------|
| GET | /api/predictions/ | List all match predictions | API Key |
| POST | /api/predictions/match/\<match_id\>/participant/\<participant_id\>/ | Submit match prediction | API Key |
| POST | /api/predictions/tournament/participant/\<participant_id\>/ | Submit tournament prediction | API Key |

## Admin Actions

| Action | Model | Description |
|--------|-------|-------------|
| Recalculate ALL points | MatchPrediction / TournamentPrediction | Calls `ScoringService.recalculate_all()` |

## Dependencies

- `apps.participants` — reads `Participant`, updates `total_points` via `ParticipantSelector`
- `apps.tournament` — reads `Match`, `TournamentConfig` via their selectors

## Notes

- `ScoringService` is not a `BaseService` subclass — it orchestrates across apps and has no single model.
- The `_normalize()` helper handles "Mbappé" == "mbappe" and similar accent variants.
- Point values are module-level constants in `services.py`, read from env at Django startup.
