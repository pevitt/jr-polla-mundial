from django.db import models

from utils.models.base_model import BaseModelUUID


class MatchPrediction(BaseModelUUID):
    participant = models.ForeignKey(
        "participants.Participant",
        on_delete=models.CASCADE,
        related_name="match_predictions",
    )
    match = models.ForeignKey(
        "tournament.Match",
        on_delete=models.CASCADE,
        related_name="predictions",
    )
    home_score = models.IntegerField()
    away_score = models.IntegerField()
    points_earned = models.IntegerField(default=0)

    class Meta:
        db_table = "predictions_match_prediction"
        unique_together = [("participant", "match")]

    def __str__(self):
        return f"{self.participant} → {self.match}: {self.home_score}-{self.away_score}"


class TournamentPrediction(BaseModelUUID):
    participant = models.OneToOneField(
        "participants.Participant",
        on_delete=models.CASCADE,
        related_name="tournament_prediction",
    )
    champion = models.CharField(max_length=100, blank=True, default="")
    top_scorer = models.CharField(max_length=100, blank=True, default="")
    champion_points = models.IntegerField(default=0)
    top_scorer_points = models.IntegerField(default=0)

    class Meta:
        db_table = "predictions_tournament_prediction"

    def __str__(self):
        return f"{self.participant} → {self.champion} / {self.top_scorer}"
