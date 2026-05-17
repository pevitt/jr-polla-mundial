# Tournament

Manages World Cup 2026 matches and tournament-level configuration. Stores match fixtures imported from football-data.org and the singleton TournamentConfig with the prediction deadline and official results (champion, top scorer) used for scoring.

## Models

### Match (UUID ID)
Represents a single World Cup match. Imported from football-data.org via the admin action. Status progresses from `scheduled` → `in_progress` → `finished`. Scores are null until the match finishes.

### TournamentConfig (UUID ID, singleton)
One record only. Holds the global prediction deadline for champion/top scorer bets, and the official champion and top scorer set by the admin after the tournament ends. Used by the predictions app to award bonus points.

## Business Rules

- `TournamentConfig` is a singleton — `save()` raises `ValidationError` if a second record is attempted. `TournamentConfigAdmin` also hides the "Add" button once one exists.
- A match with `status = finished` and null scores is not ready for point calculation.
- `import_from_api` and `update_today_results` on `MatchService` are stubs — implement after the football-data.org integration client is created in `utils/integrations/`.

## Error Codes (`T` prefix)

| Code | HTTP | Description |
|------|------|-------------|
| T00 | 500 | Unexpected error |
| T01 | 404 | Match not found |
| T02 | 400 | Error creating match |
| T03 | 400 | Error updating match |
| T04 | 404 | Tournament config not found |
| T05 | 400 | Tournament config already exists |
| T06 | 502 | Error importing matches from external API |
| T07 | 502 | Error updating results from external API |

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | /api/tournament/ | List all matches |

## Admin Actions

| Action | Description |
|--------|-------------|
| Import matches | Calls `MatchService.import_from_api()` — stub until football-data.org client exists |
| Update today's results | Calls `MatchService.update_today_results()` — stub until integration client exists |

## Dependencies

- `utils/integrations/football_data.py` — not yet implemented; required for the two admin actions above.
- `apps.predictions` — calls `MatchService.record_result()` after fetching results to trigger point calculation.

## Notes

- `home_team_code` / `away_team_code` are ISO 3166-1 alpha-2 codes (2 letters). The Telegram bot converts them to flag emojis at display time using Unicode Regional Indicator chars.
- All `match_datetime` values are stored in UTC; the bot displays them in `America/Bogota`.
