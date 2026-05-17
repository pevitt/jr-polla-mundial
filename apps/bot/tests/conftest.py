import pytest
from django.contrib.auth.models import User
from django.utils import timezone


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="testuser", first_name="Juan", last_name="García", password="pass"
    )


@pytest.fixture
def participant(user):
    from apps.participants.models import Participant

    return Participant.objects.create(user=user, telegram_id=111222333)


@pytest.fixture
def other_user(db):
    return User.objects.create_user(username="otheruser", password="pass")


@pytest.fixture
def other_participant(other_user):
    from apps.participants.models import Participant

    return Participant.objects.create(user=other_user, telegram_id=999888777)


@pytest.fixture
def upcoming_match(db):
    from apps.tournament.models import Match

    return Match.objects.create(
        external_id="461680",
        home_team="Argentina",
        home_team_code="AR",
        away_team="Brasil",
        away_team_code="BR",
        match_datetime=timezone.now() + timezone.timedelta(hours=3),
        stage="Group Stage",
        status=Match.Status.SCHEDULED,
    )


@pytest.fixture
def finished_match(db):
    from apps.tournament.models import Match

    return Match.objects.create(
        external_id="461681",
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
def tournament_config(db):
    from apps.tournament.models import TournamentConfig

    return TournamentConfig.objects.create(
        prediction_deadline=timezone.now() + timezone.timedelta(days=30),
    )
