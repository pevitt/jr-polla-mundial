import pytest
from django.contrib.auth.models import User
from django.utils import timezone


@pytest.fixture
def user(db):
    return User.objects.create_user(username="testuser", password="pass")


@pytest.fixture
def participant(user):
    from apps.participants.models import Participant

    return Participant.objects.create(user=user)


@pytest.fixture
def match_scheduled():
    from apps.tournament.models import Match

    return Match.objects.create(
        external_id="EXT001",
        home_team="Brasil",
        home_team_code="BR",
        away_team="Argentina",
        away_team_code="AR",
        match_datetime=timezone.now() + timezone.timedelta(hours=3),
        stage="Group Stage",
        status=Match.Status.SCHEDULED,
    )


@pytest.fixture
def match_finished():
    from apps.tournament.models import Match

    return Match.objects.create(
        external_id="EXT002",
        home_team="Francia",
        home_team_code="FR",
        away_team="Alemania",
        away_team_code="DE",
        match_datetime=timezone.now() - timezone.timedelta(hours=2),
        stage="Group Stage",
        status=Match.Status.FINISHED,
        home_score=2,
        away_score=1,
    )


@pytest.fixture
def tournament_config():
    from apps.tournament.models import TournamentConfig

    return TournamentConfig.objects.create(
        prediction_deadline=timezone.now() + timezone.timedelta(days=30),
    )


@pytest.fixture
def match_prediction(participant, match_finished):
    from apps.predictions.models import MatchPrediction

    return MatchPrediction.objects.create(
        participant=participant,
        match=match_finished,
        home_score=2,
        away_score=1,
        points_earned=3,
    )
