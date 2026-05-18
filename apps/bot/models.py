from django.db import models

from utils.models.base_model import BaseModelInt


class BotSession(BaseModelInt):
    class Action(models.TextChoices):
        SCORE = "score", "Score"
        CAMPEON = "campeon", "Campeón"
        GOLEADOR = "goleador", "Goleador"

    telegram_id = models.BigIntegerField(unique=True)
    action = models.CharField(max_length=20, choices=Action.choices, default=Action.SCORE)
    match_external_id = models.CharField(max_length=50, blank=True, default="")

    class Meta:
        db_table = "bot_session"
