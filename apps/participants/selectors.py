from utils.selectors.base_selector import BaseSelector

from .models import Participant


class ParticipantSelector(BaseSelector):
    model = Participant

    @classmethod
    def get_by_telegram_id(cls, telegram_id: int):
        return Participant.objects.filter(telegram_id=telegram_id).first()

    @classmethod
    def get_by_user(cls, user):
        return Participant.objects.filter(user=user).first()

    @classmethod
    def get_active(cls):
        return Participant.objects.filter(is_active=True).select_related("user")

    @classmethod
    def get_rankings(cls):
        return (
            Participant.objects.filter(is_active=True)
            .select_related("user")
            .order_by("-total_points")
        )
