from rest_framework_api_key.permissions import HasAPIKey

from .base import (
    MatchPredictionListBaseView,
    MatchPredictionSubmitBaseView,
    TournamentPredictionSubmitBaseView,
)


class MatchPredictionListView(MatchPredictionListBaseView):
    permission_classes = [HasAPIKey]


class MatchPredictionSubmitView(MatchPredictionSubmitBaseView):
    permission_classes = [HasAPIKey]


class TournamentPredictionSubmitView(TournamentPredictionSubmitBaseView):
    permission_classes = [HasAPIKey]
