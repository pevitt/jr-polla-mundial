import pytest
from django.utils import timezone


@pytest.fixture
def match_data():
    return {
        "external_id": "EXT001",
        "home_team": "Brasil",
        "home_team_code": "BR",
        "away_team": "Argentina",
        "away_team_code": "AR",
        "match_datetime": timezone.now() + timezone.timedelta(days=2),
        "stage": "Group Stage",
        "status": "scheduled",
    }


@pytest.fixture
def match(match_data):
    from apps.tournament.models import Match

    return Match.objects.create(**match_data)


@pytest.fixture
def tournament_config():
    from apps.tournament.models import TournamentConfig

    return TournamentConfig.objects.create(
        prediction_deadline=timezone.now() + timezone.timedelta(days=1),
    )
