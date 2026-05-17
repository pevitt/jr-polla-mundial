import pytest
from rest_framework.test import APIClient
from rest_framework_api_key.models import APIKey


@pytest.fixture
def api_client():
    _, key = APIKey.objects.create_key(name="test-key")
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Api-Key {key}")
    return client


@pytest.mark.django_db
class TestMatchListView:

    def test_list_matches(self, api_client, match):
        response = api_client.get("/api/tournament/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["home_team"] == "Brasil"
