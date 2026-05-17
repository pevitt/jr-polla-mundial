from utils.services.base_service import BaseService

from .exceptions import ParticipantErrorCode, ParticipantException
from .selectors import ParticipantSelector


class ParticipantService(BaseService):

    @classmethod
    def create(cls, **kwargs):
        return ParticipantSelector.create(**kwargs)

    @classmethod
    def update(cls, instance, **kwargs):
        return ParticipantSelector.update(instance, **kwargs)

    @classmethod
    def delete(cls, instance):
        return ParticipantSelector.delete(instance)

    @classmethod
    def get_by_id(cls, id):
        participant = ParticipantSelector.get_by_id(id)
        if not participant:
            raise ParticipantException(ParticipantErrorCode.P01)
        return participant

    @classmethod
    def get_all(cls):
        return ParticipantSelector.get_all()

    @classmethod
    def get_by_filters(cls, **filters):
        return ParticipantSelector.filter(**filters)

    @classmethod
    def get_rankings(cls):
        return ParticipantSelector.get_rankings()

    @classmethod
    def link_telegram(cls, telegram_id: int, participant):
        if not participant.is_active:
            raise ParticipantException(ParticipantErrorCode.P05)
        existing = ParticipantSelector.get_by_telegram_id(telegram_id)
        if existing and existing.id != participant.id:
            raise ParticipantException(ParticipantErrorCode.P04)
        return ParticipantSelector.update(participant, telegram_id=telegram_id)

    @classmethod
    def get_by_telegram_id(cls, telegram_id: int):
        participant = ParticipantSelector.get_by_telegram_id(telegram_id)
        if not participant:
            raise ParticipantException(ParticipantErrorCode.P01)
        return participant

    @classmethod
    def update_total_points(cls, participant, points: int):
        return ParticipantSelector.update(participant, total_points=points)
