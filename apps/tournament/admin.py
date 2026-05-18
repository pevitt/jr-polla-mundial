from django.contrib import admin, messages

from .models import Match, TournamentConfig
from .services import MatchService


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = [
        "home_team",
        "away_team",
        "group",
        "stage",
        "match_datetime",
        "status",
        "home_score",
        "away_score",
    ]
    list_filter = ["status", "stage", "group"]
    search_fields = ["home_team", "away_team"]
    readonly_fields = ["id", "created_at", "updated_at"]
    ordering = ["match_datetime"]
    actions = ["import_matches", "update_today_results"]

    @admin.action(description="Import matches from football-data.org")
    def import_matches(self, request, queryset):
        try:
            created = MatchService.import_from_api()
            self.message_user(request, f"Done — {created} new matches imported.", messages.SUCCESS)
        except Exception as e:
            self.message_user(request, f"Error importing matches: {e}", messages.ERROR)

    @admin.action(description="Update today's results from football-data.org")
    def update_today_results(self, request, queryset):
        try:
            updated = MatchService.update_today_results()
            self.message_user(request, f"Done — {updated} matches updated.", messages.SUCCESS)
        except Exception as e:
            self.message_user(request, f"Error updating results: {e}", messages.ERROR)


@admin.register(TournamentConfig)
class TournamentConfigAdmin(admin.ModelAdmin):
    list_display = ["prediction_deadline", "champion", "top_scorer", "updated_at"]
    readonly_fields = ["id", "created_at", "updated_at"]

    def has_add_permission(self, request):
        return not TournamentConfig.objects.exists()
