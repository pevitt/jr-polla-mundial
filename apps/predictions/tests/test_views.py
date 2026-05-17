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
class TestMatchPredictionSubmitView:

    def test_submit_prediction(self, api_client, participant, match_scheduled):
        url = f"/api/predictions/match/{match_scheduled.id}/participant/{participant.id}/"
        response = api_client.post(url, {"home_score": 2, "away_score": 1}, format="json")
        assert response.status_code == 200
        assert response.json()["home_score"] == 2

    def test_submit_rejected_for_finished_match(self, api_client, participant, match_finished):
        url = f"/api/predictions/match/{match_finished.id}/participant/{participant.id}/"
        response = api_client.post(url, {"home_score": 1, "away_score": 0}, format="json")
        assert response.status_code == 400

    def test_requires_api_key(self, participant, match_scheduled):
        client = APIClient()
        url = f"/api/predictions/match/{match_scheduled.id}/participant/{participant.id}/"
        response = client.post(url, {"home_score": 1, "away_score": 0}, format="json")
        assert response.status_code == 403


@pytest.mark.django_db
class TestTournamentPredictionSubmitView:

    def test_submit_tournament_prediction(self, api_client, participant, tournament_config):
        url = f"/api/predictions/tournament/participant/{participant.id}/"
        response = api_client.post(
            url, {"champion": "Brasil", "top_scorer": "Vinicius"}, format="json"
        )
        assert response.status_code == 200
        assert response.json()["champion"] == "Brasil"
