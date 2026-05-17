from django.conf import settings
from django.db import models

from utils.models.base_model import BaseModelUUID


class Participant(BaseModelUUID):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="participant",
    )
    telegram_id = models.BigIntegerField(null=True, blank=True, unique=True)
    is_active = models.BooleanField(default=True)
    total_points = models.IntegerField(default=0)

    class Meta:
        db_table = "participants_participant"

    def __str__(self):
        return self.user.get_full_name() or self.user.username
