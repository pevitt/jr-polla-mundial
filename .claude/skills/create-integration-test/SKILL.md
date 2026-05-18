---
name: create-integration-test
description: Guide for creating integration tests for API endpoints. Integration tests verify the full HTTP request/response cycle using DRF's APIClient against a real test database. Trigger when the user says "write integration tests", "test the endpoint", "test the API", or similar.
version: 1.0.0
color: blue
---

# Create Integration Test

Integration tests verify the full request/response cycle: HTTP request → view → service → selector → DB → response. They use DRF's `APIClient` and a real test database.

## File Location

```
apps/<app>/tests/
├── __init__.py
├── conftest.py
└── test_views.py   ← integration tests
```

## Structure

```python
import pytest
from uuid import uuid4
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.<app>.models import <ModelName>


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def authenticated_client(api_client, db_user):
    token = RefreshToken.for_user(db_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")
    return api_client


@pytest.mark.django_db(transaction=True)
class Test<ModelName>ListAPI:
    URL = "/api/<app-name>/"

    def test_get_list_returns_200(self, authenticated_client):
        <ModelName>.objects.create(name="Item 1")
        <ModelName>.objects.create(name="Item 2")

        response = authenticated_client.get(self.URL)

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data) == 2

    def test_get_list_empty_returns_200(self, authenticated_client):
        response = authenticated_client.get(self.URL)

        assert response.status_code == status.HTTP_200_OK
        assert response.data == []

    def test_get_list_unauthenticated_returns_401(self, api_client):
        response = api_client.get(self.URL)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_post_creates_and_returns_201(self, authenticated_client):
        data = {"name": "New Item"}

        response = authenticated_client.post(self.URL, data, format="json")

        assert response.status_code == status.HTTP_201_CREATED
        assert response.data["name"] == "New Item"
        assert <ModelName>.objects.filter(name="New Item").exists()

    def test_post_missing_required_field_returns_400(self, authenticated_client):
        response = authenticated_client.post(self.URL, {}, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db(transaction=True)
class Test<ModelName>DetailAPI:
    URL = "/api/<app-name>/{}/"

    def test_get_returns_200(self, authenticated_client):
        instance = <ModelName>.objects.create(name="Item")

        response = authenticated_client.get(self.URL.format(instance.id))

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "Item"

    def test_get_not_found_returns_404(self, authenticated_client):
        response = authenticated_client.get(self.URL.format(uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_patch_updates_and_returns_200(self, authenticated_client):
        instance = <ModelName>.objects.create(name="Old Name")

        response = authenticated_client.patch(
            self.URL.format(instance.id),
            {"name": "New Name"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data["name"] == "New Name"
        instance.refresh_from_db()
        assert instance.name == "New Name"

    def test_patch_not_found_returns_404(self, authenticated_client):
        response = authenticated_client.patch(
            self.URL.format(uuid4()),
            {"name": "X"},
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_delete_returns_204(self, authenticated_client):
        instance = <ModelName>.objects.create(name="Item")

        response = authenticated_client.delete(self.URL.format(instance.id))

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not <ModelName>.objects.filter(id=instance.id).exists()

    def test_delete_not_found_returns_404(self, authenticated_client):
        response = authenticated_client.delete(self.URL.format(uuid4()))

        assert response.status_code == status.HTTP_404_NOT_FOUND
```

## `conftest.py` (app level)

```python
import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def db_user(db):
    return User.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="testpass123",
    )
```

## Key Patterns

- Use `transaction=True` in `@pytest.mark.django_db` to ensure data created in setup is visible inside the test.
- Use a `URL` class variable with `{}` placeholder for path params — keeps all tests consistent.
- Always test: success case, not found, unauthenticated (401), and invalid input (400).
- After mutations (POST, PATCH, DELETE), verify DB state with `refresh_from_db()` or `.exists()`.
- For error responses, assert on the status code AND the error detail when possible.
- Use `format="json"` for all requests with a body.

## Running Tests

```bash
# Run all integration tests for the app
pytest apps/<app>/tests/test_views.py -v

# Run a specific test class
pytest apps/<app>/tests/test_views.py::<ClassName> -v
```
