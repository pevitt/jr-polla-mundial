from django.urls import path

from apps.predictions.views.api import (
    MatchPredictionListView,
    MatchPredictionSubmitView,
    TournamentPredictionSubmitView,
)

urlpatterns = [
    path("", MatchPredictionListView.as_view(), name="match-prediction-list"),
    path(
        "match/<uuid:match_id>/participant/<uuid:participant_id>/",
        MatchPredictionSubmitView.as_view(),
        name="match-prediction-submit",
    ),
    path(
        "tournament/participant/<uuid:participant_id>/",
        TournamentPredictionSubmitView.as_view(),
        name="tournament-prediction-submit",
    ),
]
