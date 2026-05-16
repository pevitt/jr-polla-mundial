# Layered Architecture Rules

These rules enforce the project's layered architecture boundaries. Violating them causes tight coupling and makes the codebase harder to maintain.

## Layer Responsibilities

```
View      → receives request, calls service, returns response
Service   → orchestrates business logic, calls selector, raises exceptions
Selector  → all DB access, extends BaseSelector
Model     → data definition only, always extends BaseModelUUID or BaseModelInt
Exception → app-specific ErrorCode enum + Exception class
```

## Layer Boundaries

- **Views** (`apps/<app>/views.py`) must NOT contain business logic or DB queries. They only deserialize input, call a service method, and serialize the response.
- **Services** (`apps/<app>/services.py`) orchestrate logic and call selectors. They must NOT call `Model.objects.*` directly — that belongs in selectors.
- **Selectors** (`apps/<app>/selectors.py`) are the only place where ORM queries exist. They extend `BaseSelector` and handle all DB access for their model.
- **Models** (`apps/<app>/models.py`) define data structure only. They must always extend `BaseModelUUID` or `BaseModelInt` from `utils/models/base_model.py`.

## Common Violations to Avoid

- Do NOT put `Model.objects.filter(...)` inside a service — use the selector.
- Do NOT put business logic or conditionals inside a view — that belongs in the service.
- Do NOT raise HTTP errors from services — raise app-specific exceptions (ErrorCode) and let DRF handle them.
- Do NOT import from another app's services or selectors — apps communicate only through their public interfaces.
- Do NOT skip the selector layer by calling ORM directly from a service, even for simple lookups.

## Base Classes (always use these)

| Layer | Base Class | Location |
|-------|-----------|----------|
| Model | `BaseModelUUID` / `BaseModelInt` | `utils/models/base_model.py` |
| Selector | `BaseSelector` | `utils/selectors/base_selector.py` |
| Service | `BaseService` | `utils/services/base_service.py` |
| Exception | `BaseAPIException` | `utils/exceptions/base_exceptions.py` |

## Error Code Convention

Each app defines its own `ErrorCode` enum with a unique prefix derived from the app name (1-3 uppercase letters). General errors use the `G` prefix (`utils/exceptions/codes.py`).
