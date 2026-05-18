---
name: create-e2e-test
description: Guide for creating end-to-end tests that simulate a complete user flow across multiple endpoints. E2E tests verify that a full business scenario works correctly from start to finish. Trigger when the user says "write e2e tests", "test the full flow", "test the complete scenario", or similar.
version: 1.0.0
color: blue
---

# Create E2E Test

E2E tests verify complete business flows that span multiple endpoints and resources. They simulate real user scenarios: create a resource, read it, update it, verify side effects, delete it.

## Difference from Integration Tests

| | Integration Test | E2E Test |
|---|---|---|
| Scope | Single endpoint | Full user flow (multiple endpoints) |
| Goal | Verify one API action works | Verify a business scenario works end to end |
| Example | `POST /api/orders/` returns 201 | Create order → add items → confirm → verify status |

## File Location

```
apps/<app>/tests/
└── test_e2e.py
```

Or for flows that span multiple apps:
```
tests/
└── e2e/
    └── test_<flow_name>.py
```

## Structure

```python
import pytest
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user_client(db):
    user = User.objects.create_user(
        username="e2euser",
        email="e2e@example.com",
        password="testpass123",
    )
    client = APIClient()
    token = RefreshToken.for_user(user)
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token.access_token}")
    return client, user


@pytest.mark.django_db(transaction=True)
class Test<Flow>FullFlow:
    """
    Scenario: <describe the business flow in one sentence>

    Steps:
    1. Create a <resource>
    2. Retrieve it and verify initial state
    3. Update it
    4. Verify the updated state and any side effects
    5. Delete it and verify it no longer exists
    """

    BASE_URL = "/api/<app-name>/"
    DETAIL_URL = "/api/<app-name>/{}/"

    def test_full_crud_flow(self, user_client):
        client, user = user_client

        # Step 1: Create
        create_response = client.post(
            self.BASE_URL,
            {"name": "E2E Item", "status": "draft"},
            format="json",
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        resource_id = create_response.data["id"]
        assert create_response.data["status"] == "draft"

        # Step 2: Read — verify initial state
        get_response = client.get(self.DETAIL_URL.format(resource_id))
        assert get_response.status_code == status.HTTP_200_OK
        assert get_response.data["name"] == "E2E Item"

        # Step 3: Update
        update_response = client.patch(
            self.DETAIL_URL.format(resource_id),
            {"status": "active"},
            format="json",
        )
        assert update_response.status_code == status.HTTP_200_OK
        assert update_response.data["status"] == "active"

        # Step 4: Read — verify updated state
        get_updated = client.get(self.DETAIL_URL.format(resource_id))
        assert get_updated.data["status"] == "active"

        # Step 5: Delete and verify
        delete_response = client.delete(self.DETAIL_URL.format(resource_id))
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT

        get_deleted = client.get(self.DETAIL_URL.format(resource_id))
        assert get_deleted.status_code == status.HTTP_404_NOT_FOUND

    def test_<specific_business_scenario>(self, user_client):
        """
        Scenario: <describe what specific rule or constraint this tests>
        e.g. "A user cannot create more than 3 active items"
        """
        client, user = user_client

        # Setup: create the prerequisite state
        # ...

        # Action: trigger the scenario
        # ...

        # Assert: verify the outcome and any side effects
        # ...
```

## Key Patterns

- Write the scenario as a docstring comment at the class level — it documents what business rule is being verified, not just the technical steps.
- Each test method is a complete, independent scenario. Do not split a flow across multiple test methods.
- Use `transaction=True` to ensure all DB writes are visible across the full flow.
- Assert intermediate states (after step 2, after step 3) — not just the final result. This helps pinpoint exactly where a flow breaks.
- Test the unhappy path too: what happens if a step fails midway through a flow?
- For flows that span multiple apps, put the test in `tests/e2e/` at the project root, not inside an individual app.

## When to Write E2E vs Integration Tests

Write an **E2E test** when:
- The feature has a clear multi-step user journey
- Multiple resources interact with each other
- You want to verify a business rule that only manifests across multiple operations

Write an **integration test** instead when:
- You only need to verify a single endpoint works
- The behavior is self-contained in one request/response cycle

## Running Tests

```bash
# Run all e2e tests
pytest apps/<app>/tests/test_e2e.py -v

# Or from the project root e2e folder
pytest tests/e2e/ -v
```
