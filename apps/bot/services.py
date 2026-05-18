from .models import BotSession
from .selectors import BotSessionSelector


class BotSessionService:

    @classmethod
    def set_score_session(cls, telegram_id: int, match_external_id: str) -> BotSession:
        return BotSessionSelector.set_session(
            telegram_id=telegram_id,
            action=BotSession.Action.SCORE,
            match_external_id=match_external_id,
        )

    @classmethod
    def set_campeon_session(cls, telegram_id: int) -> BotSession:
        return BotSessionSelector.set_session(
            telegram_id=telegram_id,
            action=BotSession.Action.CAMPEON,
        )

    @classmethod
    def set_goleador_session(cls, telegram_id: int) -> BotSession:
        return BotSessionSelector.set_session(
            telegram_id=telegram_id,
            action=BotSession.Action.GOLEADOR,
        )

    @classmethod
    def get_session(cls, telegram_id: int):
        return BotSessionSelector.get_by_telegram_id(telegram_id)

    @classmethod
    def clear_session(cls, telegram_id: int) -> None:
        BotSessionSelector.clear_session(telegram_id)
