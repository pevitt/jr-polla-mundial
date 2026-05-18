# Change Impact: Bot UX Refactor — Inline Buttons, BotSession, and Group-based Match Display

**Date**: 2026-05-18
**Branch**: main
**Changed files**:
- `apps/tournament/models.py` — new `group` field on `Match`
- `apps/tournament/migrations/` — new migration required
- `utils/integrations/football_data/client.py` — `_parse_match` adds `"group"` key
- `apps/tournament/services.py` — `MatchService.import_from_api` passes `group`
- `apps/tournament/serializers.py` — `MatchSerializer` adds `group` to fields
- `apps/bot/models.py` — new file, `BotSession` model (new migration required)
- `utils/integrations/telegram/client.py` — `send_message` gains `reply_markup`; new `answer_callback_query`
- `apps/bot/views.py` — adds `callback_query` and plain-text routing branches
- `apps/bot/handlers.py` — `handle_start` returns dict; `handle_partidos`/`handle_mispronosticos` gain inline keyboards; new `handle_callback`, `handle_score_input`; `dispatch` handles plain-text button labels

## Summary

This refactor touches six distinct layers simultaneously. The most disruptive changes are in `apps/bot/`: the handler return type changes from `str` to `dict | str` for several functions (breaking every existing handler test that asserts on the string reply), and `views.py` must be able to unpack either type and forward the new `reply_markup` key to `TelegramClient.send_message`. The new `BotSession` model introduces a DB dependency into an app that currently has none, requiring a migration, an `AppConfig` update, and a new selector/service layer if the architecture rules are honoured.

---

## Impact by Layer

### Models

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/tournament/models.py` | 13–22 | `group` field added to `Match`; the field has `blank=True, default=""` so existing rows are safe but a migration is required before any code that reads it runs | High | Run `python manage.py makemigrations tournament` and commit the migration alongside the model change. |
| `apps/bot/models.py` (new) | — | New `BotSession` model in an app that currently has no models. `AppConfig.default_auto_field` is already `BigAutoField` which suits a plain int PK, but `BaseModelInt` from `utils/models/base_model.py` must be used as the base class to honour architecture rules. | High | Create the file, extend `BaseModelInt`, run `python manage.py makemigrations bot`. |

### Selectors

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/bot/` (missing) | — | `BotSession` will be queried in `handle_callback` (save session) and `handle_score_input` (load + delete session). With no selector layer, handlers will call ORM directly — a layered-architecture violation. | High | Create `apps/bot/selectors.py` with a `BotSessionSelector(BaseSelector)` that exposes `get_by_telegram_id`, `create`, and `delete`. |
| `apps/tournament/selectors.py` | 16–36 | `handle_partidos` currently calls `MatchService.get_open_for_prediction()` which returns matches in default `ordering = ["match_datetime"]`. The new plan groups by `group` field. No selector change is strictly required, but a `get_grouped_by_stage` helper would avoid sorting/grouping logic in the handler. | Low | Optional: add `get_grouped_by_stage()` to `MatchSelector` that orders by `group`, `match_datetime`. Otherwise group in the handler (acceptable for display-only logic). |

### Services

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/tournament/services.py` | 56–69 (`import_from_api`) | Currently spreads the `data` dict (which will now contain `"group"`) into `MatchSelector.create/update`. Because `Match` will have the `group` field, this will work automatically — **no code change needed** beyond the migration. However the field must exist in the DB before `import_from_api` runs. | Medium | Confirm migration is applied before running the import command in any environment. No logic change needed. |
| `apps/bot/` (missing) | — | `handle_callback` and `handle_score_input` need to create/fetch/delete `BotSession` instances. This logic must live in a `BotSessionService` (or at minimum be routed through `BotSessionSelector`) — not inline ORM calls inside the handler. | High | Create `apps/bot/services.py` with a `BotSessionService` that wraps selector calls for create, get_by_telegram_id, and delete. |

### Serializers

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/tournament/serializers.py` | 6–10 (`MatchSerializer`) | Currently uses `fields = "__all__"`. Adding `group` to the model means it will appear automatically in API responses without any code change. If the plan explicitly lists `group` in the fields tuple it is also fine. No breaking change. | Low | No action required; `__all__` will include `group` automatically. If explicit fields list is preferred for documentation purposes, add `"group"` to the tuple. |

### Views

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/bot/views.py` | 36–38 (message extraction) | Currently: `message = data.get("message") or data.get("edited_message")`. When `callback_query` arrives this will be `None` and the view returns `{"ok": True}` early — the callback is silently dropped. Must add a `callback_query` branch before the early return. | High | Add `callback_query = data.get("callback_query")` branch. Extract `callback_query_id`, `telegram_id`, `chat_id`, `data` field; call `handlers.handle_callback`; then call `TelegramClient.answer_callback_query(callback_query_id)`. |
| `apps/bot/views.py` | 44–45 (non-command guard) | Line 44: `if not text or not text.startswith("/"):` returns early and drops ALL non-command text. New `handle_score_input` and plain-text button routing require this guard to be replaced with conditional logic that checks `BotSession` existence or matches known button labels. | High | Replace the early-return guard with routing: if text starts with `/` dispatch as command; elif text matches a known ReplyKeyboard label call the appropriate handler; else call `handle_score_input` if a `BotSession` exists for this `telegram_id`, otherwise ignore. |
| `apps/bot/views.py` | 50–53 (`handlers.dispatch` call) | `dispatch` currently returns a `str`. After the refactor some handlers return a `dict` with `"text"` and `"reply_markup"` keys. The view must unpack the response type before calling `TelegramClient.send_message`. | High | After calling a handler (or dispatch), check `isinstance(reply, dict)` and extract `reply["text"]` and `reply.get("reply_markup")`, passing `reply_markup` to `send_message`. |
| `apps/tournament/views.py` | 8–11 (`MatchListView`) | Uses `MatchSerializer` with `__all__`. After the migration `group` will appear in the API response. This is a backwards-compatible additive change. | Low | No action required. Verify API consumers (if any) can tolerate the new field. |

### Tests

| File | Line | Impact | Risk | Recommendation |
|------|------|--------|------|----------------|
| `apps/bot/tests/test_handlers.py` | 17–19 (`TestHandleStart`) | `handle_start` will return a `dict` with `"text"` and `"reply_markup"` keys. Tests on lines 17–24 do `assert "..." in reply` on a string — these will break with `TypeError`. | High | Update `TestHandleStart` to do `assert "..." in reply["text"]` (or extract the text before asserting). |
| `apps/bot/tests/test_handlers.py` | 29–40 (`TestHandlePartidos`) | `handle_partidos` will return a `dict`. All string-in-reply assertions on lines 32–39 will break. Additionally the fixture on line 34 (`upcoming_match`) does not set a `group` field — once `group` is required for display grouping, the fixture may need updating. | High | Update assertions to use `reply["text"]`; consider adding `group="GROUP_A"` to the `upcoming_match` fixture in `conftest.py`. |
| `apps/bot/tests/conftest.py` | 33–44 (`upcoming_match` fixture) | `Match.objects.create(...)` call does not include the new `group` field. Because `group` has `default=""` this will not raise an error, but tests that assert on group-based display in `handle_partidos` will see an empty group. | Medium | Add `group="GROUP_A"` to the `upcoming_match` and `finished_match` fixtures so handler tests can assert on group display logic. |
| `apps/bot/tests/conftest.py` | 48–63 (`finished_match` fixture) | Same as above — no `group` field, will default to `""`. | Medium | Add `group="GROUP_A"` or appropriate stage value. |
| `apps/bot/tests/test_handlers.py` | 140–161 (`TestHandleMisPronosticos`) | `handle_mispronosticos` will return a `dict`. All string-in-reply assertions on lines 141–161 will break. | High | Update assertions to use `reply["text"]`. |
| `apps/bot/tests/test_handlers.py` | 4 (imports) | Imports `dispatch`, `handle_mispronosticos`, `handle_posiciones`, `handle_start` at module level. `handle_posiciones` is not changing its return type per the plan, but if it is also updated to return a dict (e.g. with the ReplyKeyboardMarkup), the `TestHandlePosiciones` assertions will also break. | Medium | Confirm which handlers change return type; update all affected assertions proactively. |
| `apps/tournament/tests/conftest.py` | 6–16 (`match_data` fixture) | The `match_data` dict does not include `group`. Because `group` has `default=""` this is safe, but `TestMatchService.test_create_match` will produce a match with `group=""`. | Low | Add `"group": "GROUP_A"` to the `match_data` fixture to keep tests representative. |
| `apps/predictions/tests/conftest.py` | 18–49 (`match_scheduled`, `match_finished` fixtures) | Same — `Match.objects.create` calls without `group`. Safe due to default, but tests are less representative. | Low | Add `group="GROUP_A"` to both fixtures. |
| `apps/bot/tests/` | — | No test file covers `callback_query` handling in `views.py` or the new `handle_callback` / `handle_score_input` handlers. New tests must be written. | High | Write `test_views.py` in `apps/bot/tests/` covering: valid `callback_query` update dispatches `handle_callback` and calls `answer_callback_query`; plain-text button labels route to correct handler; score input text routes to `handle_score_input` when a `BotSession` exists; score input is ignored when no `BotSession` exists. Write `TestHandleCallback` and `TestHandleScoreInput` classes in `test_handlers.py`. |
| `apps/tournament/tests/test_views.py` | 17–19 (`TestMatchListView`) | `test_list_matches` asserts `data[0]["home_team"] == "Brasil"`. After `group` is added to the serializer response, the JSON will contain a `"group"` key. The existing assertion still passes — no breakage, but consider adding `assert data[0]["group"] == ""` or the expected value. | Low | No immediate action; optionally assert on `"group"` field to lock the contract. |

---

## Action Plan

Ordered by priority:

1. [ ] **HIGH** — `apps/bot/views.py` (line 36–38): Add `callback_query` extraction branch before the early-return guard. Extract `callback_query_id`, `from.id` as `telegram_id`, `message.chat.id` as `chat_id`, and `data` field. Call `handlers.handle_callback(data, telegram_id, chat_id)`, then call `TelegramClient.answer_callback_query(callback_query_id)`.

2. [ ] **HIGH** — `apps/bot/views.py` (line 44–45): Replace the `if not text or not text.startswith("/")` early-return guard with multi-branch routing: command dispatch → handler dispatch → button label routing → score input routing via `BotSession` lookup → ignore.

3. [ ] **HIGH** — `apps/bot/views.py` (line 50–57): After every handler call, check `isinstance(reply, dict)` and pass `reply.get("reply_markup")` as keyword argument to `TelegramClient.send_message`, using `reply["text"]` as the text body.

4. [ ] **HIGH** — `apps/bot/models.py` (new file): Create `BotSession(BaseModelInt)` with `telegram_id = BigIntegerField(unique=True)` and `match_external_id = CharField(max_length=50)`. Run `makemigrations bot`.

5. [ ] **HIGH** — `apps/bot/selectors.py` (new file): Create `BotSessionSelector(BaseSelector)` with `get_by_telegram_id(telegram_id)`, and rely on inherited `create` and `delete`. This is required by the layered-architecture rules — no direct ORM in handlers or services.

6. [ ] **HIGH** — `apps/bot/services.py` (new file): Create `BotSessionService(BaseService)` wrapping `BotSessionSelector` for `create_or_replace(telegram_id, match_external_id)`, `get_by_telegram_id(telegram_id)`, and `delete(session)`. Handlers call this service, not the selector directly.

7. [ ] **HIGH** — `apps/tournament/models.py` (line 19): Add `group = models.CharField(max_length=50, blank=True, default="")` after the `stage` field. Run `makemigrations tournament` to generate the migration.

8. [ ] **HIGH** — `apps/bot/tests/test_handlers.py` (lines 17–24, 29–39, 140–161): Update all `assert "..." in reply` assertions for `handle_start`, `handle_partidos`, and `handle_mispronosticos` to use `reply["text"]` since these handlers will return dicts. Add new test classes `TestHandleCallback` and `TestHandleScoreInput`.

9. [ ] **HIGH** — `apps/bot/tests/` (missing `test_views.py`): Write webhook view integration tests covering `callback_query` updates, plain-text button routing, score input routing with and without a `BotSession`, and the existing command flow.

10. [ ] **HIGH** — `utils/integrations/telegram/client.py` (line 13): Extend `send_message` signature to accept `reply_markup: dict = None`. When provided, include it in the JSON payload. Add `answer_callback_query(callback_query_id: str)` classmethod that POSTs to Telegram's `answerCallbackQuery` method.

11. [ ] **MEDIUM** — `utils/integrations/football_data/client.py` (`_parse_match`, line 127–138): Add `"group": raw.get("group") or ""` to the returned dict. Verify `import_from_api` in `MatchService` continues to work — the field is spread via `**data` into `MatchSelector.create/update`, so no change to `services.py` is needed beyond confirming the migration is applied.

12. [ ] **MEDIUM** — `apps/bot/handlers.py` (`handle_start`, line 57): Change return type to `dict` with `"text"` and `"reply_markup"` keys (ReplyKeyboardMarkup). Ensure the `dispatch` function's unknown-command fallback still returns a plain string (or also migrate to dict) and that `views.py` handles both types.

13. [ ] **MEDIUM** — `apps/bot/handlers.py` (`handle_partidos`, line 78): Update to group matches by `group` field (GROUP_A, GROUP_B, …) for group-stage matches and by `stage` for knockout rounds. Each match entry should include an inline keyboard button.

14. [ ] **MEDIUM** — `apps/bot/handlers.py` (`handle_mispronosticos`, line 220): Update to include inline "Editar" buttons on open predictions. Change return type to `dict`.

15. [ ] **MEDIUM** — `apps/bot/handlers.py` (`dispatch`, line 33): Add routing for plain-text button labels ("⚽ Pronosticar", "📋 Mis pronósticos", "🏆 Posiciones", "🥇 Campeón / Goleador") that map to existing handlers. Also add new `handle_callback` and `handle_score_input` entries.

16. [ ] **MEDIUM** — `apps/bot/tests/conftest.py` (lines 33–63): Add `group="GROUP_A"` to `upcoming_match` and `finished_match` fixtures so handler tests that assert on group-based display work correctly.

17. [ ] **LOW** — `apps/tournament/tests/conftest.py` (lines 6–16): Add `"group": "GROUP_A"` to the `match_data` fixture dict so `TestMatchService` tests create representative data.

18. [ ] **LOW** — `apps/predictions/tests/conftest.py` (lines 18–49): Add `group="GROUP_A"` to `match_scheduled` and `match_finished` fixtures for consistency.

19. [ ] **LOW** — `apps/tournament/admin.py` (line 9–13, `list_display`): Consider adding `"group"` to `list_display` and `list_filter` so admins can filter matches by group in the Django Admin panel.

20. [ ] **LOW** — `apps/tournament/views.py` (line 8–11): No code change needed. After migration, `MatchSerializer` with `fields = "__all__"` will include `group` automatically. Verify no external API consumer breaks on the new field.
