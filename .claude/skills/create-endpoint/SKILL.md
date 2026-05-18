---
name: create-endpoint
description: Guide for creating API endpoints following the base/portal view pattern. Use when adding a new endpoint, creating a new view, or wiring a URL route. The pattern separates business logic (base view) from authentication (portal view). Trigger when the user says "add an endpoint", "create an API for", "expose X via API", or similar.
version: 1.0.0
color: blue
---

# Create Endpoint

This project uses a two-layer view architecture:
- **Base view** (`views/base.py`) — contains the business logic: input validation, service call, response. No authentication.
- **Portal view** (`views/api.py`) — extends the base view and adds authentication. No business logic.

This separation allows the same base view to be reused across multiple portals (api, app) with different auth requirements.

## App Structure for Views

If the app still has a flat `views.py`, migrate it to the `views/` package first:

```bash
mkdir -p apps/<app>/views
touch apps/<app>/views/__init__.py
# Move existing content from views.py to views/base.py
mv apps/<app>/views.py apps/<app>/views/base.py
touch apps/<app>/views/api.py
```

Final structure:
```
apps/<app>/
├── views/
│   ├── __init__.py
│   ├── base.py      # business logic, no auth
│   └── api.py       # extends base, adds JWT auth
└── urls.py
```

## Workflow

1. Identify which portal the endpoint serves (`api` for now — `app` only if explicitly requested).
2. Check if the service method already exists. If not, implement it first following the layered architecture.
3. Create or update the base view in `views/base.py`.
4. Create or update the portal view in `views/api.py`.
5. Register the URL in `urls.py`.

## Step 1: Create the Base View (`views/base.py`)

The base view contains all the logic. No authentication here.

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers, status

from ..<app>.services import <ModelName>Service
from ..<app>.exceptions import <AppName>Exception


class <ModelName>ListView(APIView):
    class InputSerializer(serializers.Serializer):
        # define input fields for POST/PATCH
        name = serializers.CharField(max_length=255)

    class OutputSerializer(serializers.Serializer):
        # define output fields
        id = serializers.UUIDField()
        name = serializers.CharField()
        created_at = serializers.DateTimeField()

    def get(self, request):
        items = <ModelName>Service.get_all()
        return Response(self.OutputSerializer(items, many=True).data)

    def post(self, request):
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        item = <ModelName>Service.create(**serializer.validated_data)
        return Response(self.OutputSerializer(item).data, status=status.HTTP_201_CREATED)


class <ModelName>DetailView(APIView):
    class InputSerializer(serializers.Serializer):
        name = serializers.CharField(max_length=255, required=False)

    class OutputSerializer(serializers.Serializer):
        id = serializers.UUIDField()
        name = serializers.CharField()
        created_at = serializers.DateTimeField()
        updated_at = serializers.DateTimeField()

    def get(self, request, pk):
        item = <ModelName>Service.get_by_id(pk)
        return Response(self.OutputSerializer(item).data)

    def patch(self, request, pk):
        item = <ModelName>Service.get_by_id(pk)
        serializer = self.InputSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        item = <ModelName>Service.update(item, **serializer.validated_data)
        return Response(self.OutputSerializer(item).data)

    def delete(self, request, pk):
        item = <ModelName>Service.get_by_id(pk)
        <ModelName>Service.delete(item)
        return Response(status=status.HTTP_204_NO_CONTENT)
```

### Key Patterns

- Define `InputSerializer` and `OutputSerializer` as inner classes of the view.
- Always call `serializer.is_valid(raise_exception=True)` before using data — DRF returns 400 automatically on validation errors.
- Call the service, never the selector directly.
- App exceptions raised by the service bubble up and are handled by DRF's exception handler.
- Keep views thin: deserialize → call service → serialize → respond.

## Step 2: Create the Portal View (`views/api.py`)

The portal view only adds authentication. No business logic — ever.

```python
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated

from .base import <ModelName>ListView, <ModelName>DetailView


class <ModelName>ListAPIView(<ModelName>ListView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]


class <ModelName>DetailAPIView(<ModelName>DetailView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
```

If in the future an `app` portal is needed with different auth, create `views/app.py` extending the same base views with the appropriate authentication classes.

## Step 3: Register the URL (`urls.py`)

```python
from django.urls import path
from .views.api import <ModelName>ListAPIView, <ModelName>DetailAPIView

urlpatterns = [
    path("", <ModelName>ListAPIView.as_view(), name="<model>-list"),
    path("<uuid:pk>/", <ModelName>DetailAPIView.as_view(), name="<model>-detail"),
]
```

### URL Conventions

- Use kebab-case for URL segments: `order-items/`, not `order_items/`.
- Use `<uuid:pk>` for UUID primary keys, `<int:pk>` for integer PKs.
- Always provide a `name` for reverse URL resolution.

## Step 4: Register in Root URLs (`config/urls.py`)

If this is the first endpoint for the app:

```python
from django.urls import path, include

urlpatterns = [
    path("api/<app-name>/", include("apps.<app>.urls")),
]
```

## Checklist

Before considering an endpoint complete:

- [ ] Service method exists and is tested
- [ ] Base view created in `views/base.py` with `InputSerializer` and `OutputSerializer`
- [ ] `serializer.is_valid(raise_exception=True)` called before use
- [ ] Portal view created in `views/api.py` with JWT auth
- [ ] URL registered in `urls.py` with kebab-case path and `name`
- [ ] App included in `config/urls.py` (if new app)
- [ ] Tests written for the new endpoint
