import pytest
from django.contrib.auth.models import User

from apps.participants.exceptions import ParticipantErrorCode, ParticipantException
from apps.participants.services import ParticipantService


@pytest.mark.django_db
class TestParticipantService:

    def test_get_by_id(self, participant):
        result = ParticipantService.get_by_id(participant.id)
        assert result.id == participant.id

    def test_get_by_id_not_found(self):
        import uuid

        with pytest.raises(ParticipantException) as exc:
            ParticipantService.get_by_id(uuid.uuid4())
        assert exc.value.detail["code"] == ParticipantErrorCode.P01.value["code"]

    def test_link_telegram(self, participant):
        result = ParticipantService.link_telegram(999888777, participant)
        assert result.telegram_id == 999888777

    def test_link_telegram_already_taken(self, participant, active_participant_with_telegram):
        with pytest.raises(ParticipantException) as exc:
            ParticipantService.link_telegram(
                active_participant_with_telegram.telegram_id, participant
            )
        assert exc.value.detail["code"] == ParticipantErrorCode.P04.value["code"]

    def test_link_telegram_inactive_participant(self, participant):
        from apps.participants.selectors import ParticipantSelector

        ParticipantSelector.update(participant, is_active=False)
        with pytest.raises(ParticipantException) as exc:
            ParticipantService.link_telegram(111222333, participant)
        assert exc.value.detail["code"] == ParticipantErrorCode.P05.value["code"]

    def test_get_by_telegram_id(self, active_participant_with_telegram):
        result = ParticipantService.get_by_telegram_id(123456789)
        assert result.id == active_participant_with_telegram.id

    def test_get_by_telegram_id_not_found(self):
        with pytest.raises(ParticipantException) as exc:
            ParticipantService.get_by_telegram_id(000000000)
        assert exc.value.detail["code"] == ParticipantErrorCode.P01.value["code"]

    def test_update_total_points(self, participant):
        result = ParticipantService.update_total_points(participant, 21)
        assert result.total_points == 21

    def test_get_rankings_ordered_by_points(self, db):
        user1 = User.objects.create_user(username="user1")
        user2 = User.objects.create_user(username="user2")
        from apps.participants.models import Participant

        p1 = Participant.objects.create(user=user1, total_points=5)
        p2 = Participant.objects.create(user=user2, total_points=15)
        rankings = list(ParticipantService.get_rankings())
        assert rankings[0].id == p2.id
        assert rankings[1].id == p1.id
