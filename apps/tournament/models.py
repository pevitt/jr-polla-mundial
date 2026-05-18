from django.core.exceptions import ValidationError
from django.db import models

from utils.models.base_model import BaseModelUUID


class Match(BaseModelUUID):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        IN_PROGRESS = "in_progress", "In Progress"
        FINISHED = "finished", "Finished"

    external_id = models.CharField(max_length=50, unique=True)
    home_team = models.CharField(max_length=100)
    home_team_code = models.CharField(max_length=2)
    away_team = models.CharField(max_length=100)
    away_team_code = models.CharField(max_length=2)
    match_datetime = models.DateTimeField()
    stage = models.CharField(max_length=100)
    group = models.CharField(max_length=50, blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    home_score = models.IntegerField(null=True, blank=True)
    away_score = models.IntegerField(null=True, blank=True)

    class Meta:
        db_table = "tournament_match"
        ordering = ["match_datetime"]

    def __str__(self):
        return (
            f"{self.home_team} vs {self.away_team} ({self.match_datetime:%Y-%m-%d})"  # noqa: E501
        )


class TournamentConfig(BaseModelUUID):
    prediction_deadline = models.DateTimeField()
    champion = models.CharField(max_length=100, null=True, blank=True)
    top_scorer = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        db_table = "tournament_config"

    def save(self, *args, **kwargs):
        if not self.pk and TournamentConfig.objects.exists():
            raise ValidationError("Only one TournamentConfig instance is allowed.")  # noqa: E501
        super().save(*args, **kwargs)

    def __str__(self):
        return "Tournament Configuration"
