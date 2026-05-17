from django.contrib import admin, messages

from .models import MatchPrediction, TournamentPrediction
from .services import ScoringService


@admin.register(MatchPrediction)
class MatchPredictionAdmin(admin.ModelAdmin):
    list_display = [
        "participant",
        "match",
        "home_score",
        "away_score",
        "points_earned",
        "updated_at",
    ]
    list_filter = ["match__status", "match__stage"]
    search_fields = ["participant__user__username", "match__home_team", "match__away_team"]
    readonly_fields = ["id", "points_earned", "created_at", "updated_at"]
    actions = ["recalculate_all_points"]

    @admin.action(description="Recalculate ALL points from scratch")
    def recalculate_all_points(self, request, queryset):
        try:
            ScoringService.recalculate_all()
            self.message_user(request, "All points recalculated successfully.", messages.SUCCESS)
        except Exception as e:
            self.message_user(request, f"Error recalculating points: {e}", messages.ERROR)


@admin.register(TournamentPrediction)
class TournamentPredictionAdmin(admin.ModelAdmin):
    list_display = ["participant", "champion", "top_scorer", "champion_points", "top_scorer_points"]
    search_fields = ["participant__user__username"]
    readonly_fields = ["id", "champion_points", "top_scorer_points", "created_at", "updated_at"]
    actions = ["recalculate_all_points"]

    @admin.action(description="Recalculate ALL points from scratch")
    def recalculate_all_points(self, request, queryset):
        try:
            ScoringService.recalculate_all()
            self.message_user(request, "All points recalculated successfully.", messages.SUCCESS)
        except Exception as e:
            self.message_user(request, f"Error recalculating points: {e}", messages.ERROR)
