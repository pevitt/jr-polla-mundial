from utils.selectors.base_selector import BaseSelector

from .models import BotSession


class BotSessionSelector(BaseSelector):
    model = BotSession

    @classmethod
    def get_by_telegram_id(cls, telegram_id: int):
        return BotSession.objects.filter(telegram_id=telegram_id).first()

    @classmethod
    def set_session(cls, telegram_id: int, action: str, match_external_id: str = ""):
        existing = cls.get_by_telegram_id(telegram_id)
        if existing:
            return cls.update(existing, action=action, match_external_id=match_external_id)
        return cls.create(
            telegram_id=telegram_id, action=action, match_external_id=match_external_id
        )

    @classmethod
    def clear_session(cls, telegram_id: int) -> None:
        BotSession.objects.filter(telegram_id=telegram_id).delete()
