---
name: create-unit-test
description: Guide for creating unit tests for services and selectors. Unit tests verify business logic in isolation using pytest-django with a real test database. Trigger when the user says "write unit tests", "add tests for the service", "test this selector", or similar.
version: 1.0.0
color: blue
---

# Create Unit Test

Unit tests verify individual components in isolation. In this project:
- **Service tests** — test business logic, mock the selector
- **Selector tests** — test DB queries with a real test database

## File Location

```
apps/<app>/tests/
├── __init__.py
├── conftest.py
├── test_services.py   ← service unit tests
└── test_selectors.py  ← selector unit tests (if needed separately)
```

One test class per service or selector being tested.

## Type 1: Service Tests

Services contain business logic and call selectors. Test them by mocking the selector so the test focuses purely on the service logic.

### Structure

```python
import pytest
from unittest.mock import patch, MagicMock
from uuid import uuid4

from apps.<app>.services import <ModelName>Service
from apps.<app>.exceptions import <AppName>Exception, <AppName>ErrorCode


class Test<ModelName>ServiceCreate:
    def test_create_success(self):
        with patch("apps.<app>.services.<ModelName>Selector.create") as mock_create:
            mock_instance = MagicMock()
            mock_instance.id = uuid4()
            mock_instance.name = "Test"
            mock_create.return_value = mock_instance

            result = <ModelName>Service.create(name="Test")

            mock_create.assert_called_once_with(name="Test")
            assert result.name == "Test"

    def test_create_raises_on_selector_failure(self):
        with patch("apps.<app>.services.<ModelName>Selector.create") as mock_create:
            mock_create.side_effect = Exception("DB error")

            with pytest.raises(Exception):
                <ModelName>Service.create(name="Test")


class Test<ModelName>ServiceGetById:
    def test_get_by_id_success(self):
        mock_instance = MagicMock()
        mock_instance.id = uuid4()

        with patch("apps.<app>.services.<ModelName>Selector.get_by_id") as mock_get:
            mock_get.return_value = mock_instance

            result = <ModelName>Service.get_by_id(mock_instance.id)

            assert result == mock_instance

    def test_get_by_id_not_found_raises_exception(self):
        with patch("apps.<app>.services.<ModelName>Selector.get_by_id") as mock_get:
            mock_get.return_value = None

            with pytest.raises(<AppName>Exception) as exc:
                <ModelName>Service.get_by_id(uuid4())

            assert exc.value.status_code == 404
```

### Key Patterns

- Patch at the service level: `patch("apps.<app>.services.<ModelName>Selector.<method>")`.
- Use `MagicMock()` for returned instances — set only the attributes the test needs.
- Test both the happy path and the error path for every public service method.
- For error cases, assert on the exception type and the HTTP status code.
- No `@pytest.mark.django_db` needed — no real DB access.

## Type 2: Selector Tests

Selectors do DB queries. Test them with a real test database using `pytest-django`.

### Structure

```python
import pytest
from uuid import uuid4

from apps.<app>.models import <ModelName>
from apps.<app>.selectors import <ModelName>Selector


@pytest.mark.django_db
class Test<ModelName>SelectorGetById:
    def test_returns_instance_when_found(self):
        instance = <ModelName>.objects.create(name="Test")

        result = <ModelName>Selector.get_by_id(instance.id)

        assert result == instance

    def test_returns_none_when_not_found(self):
        result = <ModelName>Selector.get_by_id(uuid4())

        assert result is None


@pytest.mark.django_db
class Test<ModelName>SelectorCreate:
    def test_creates_and_returns_instance(self):
        result = <ModelName>Selector.create(name="Test")

        assert result.id is not None
        assert result.name == "Test"
        assert <ModelName>.objects.filter(id=result.id).exists()


@pytest.mark.django_db
class Test<ModelName>SelectorFilter:
    def test_filter_returns_matching_instances(self):
        <ModelName>.objects.create(name="Match", status="active")
        <ModelName>.objects.create(name="No match", status="inactive")

        result = <ModelName>Selector.filter(status="active")

        assert len(result) == 1
        assert result[0].name == "Match"

    def test_filter_returns_empty_when_no_match(self):
        result = <ModelName>Selector.filter(status="nonexistent")

        assert list(result) == []
```

### Key Patterns

- Always mark selector tests with `@pytest.mark.django_db`.
- Create test data directly with `Model.objects.create()` — no factories needed for simple cases.
- Test both the found and not-found cases for every read method.
- For write methods, assert both the return value and the DB state.
- Keep tests independent — each test creates its own data and does not depend on other tests.

## `conftest.py`

Keep the conftest minimal. Only add fixtures that are reused across multiple test files:

```python
import pytest
from apps.<app>.models import <ModelName>


@pytest.fixture
def sample_<model>():
    return <ModelName>.objects.create(name="Sample", status="active")
```

## Running Tests

```bash
# Run all tests for the app
pytest apps/<app>/tests/ -v

# Run a specific test class
pytest apps/<app>/tests/test_services.py::<ClassName> -v

# Run with coverage
pytest apps/<app>/tests/ --cov=apps/<app> --cov-report=term-missing
```
