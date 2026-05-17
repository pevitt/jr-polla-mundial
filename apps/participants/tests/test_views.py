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
class TestParticipantListView:

    def test_list_participants(self, api_client, participant):
        response = api_client.get("/api/participants/")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["username"] == "testuser"

    def test_list_requires_api_key(self, participant):
        client = APIClient()
        response = client.get("/api/participants/")
        assert response.status_code == 403


@pytest.mark.django_db
class TestParticipantDetailView:

    def test_get_participant(self, api_client, participant):
        response = api_client.get(f"/api/participants/{participant.id}/")
        assert response.status_code == 200
        assert response.json()["username"] == "testuser"

    def test_get_not_found(self, api_client):
        import uuid

        response = api_client.get(f"/api/participants/{uuid.uuid4()}/")
        assert response.status_code == 404
