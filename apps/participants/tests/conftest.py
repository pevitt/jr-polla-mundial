import pytest
from django.contrib.auth.models import User


@pytest.fixture
def user(db):
    return User.objects.create_user(username="testuser", password="pass", first_name="Test")


@pytest.fixture
def participant(user):
    from apps.participants.models import Participant

    return Participant.objects.create(user=user)


@pytest.fixture
def active_participant_with_telegram(db):
    from django.contrib.auth.models import User

    from apps.participants.models import Participant

    other_user = User.objects.create_user(username="otheruser", password="pass")
    return Participant.objects.create(user=other_user, telegram_id=123456789)
