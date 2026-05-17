from django.db.models import Sum

from utils.selectors.base_selector import BaseSelector

from .models import MatchPrediction, TournamentPrediction


class MatchPredictionSelector(BaseSelector):
    model = MatchPrediction

    @classmethod
    def get_by_participant_and_match(cls, participant, match):
        return MatchPrediction.objects.filter(participant=participant, match=match).first()

    @classmethod
    def get_by_match(cls, match):
        return MatchPrediction.objects.filter(match=match).select_related("participant")

    @classmethod
    def get_by_participant(cls, participant):
        return MatchPrediction.objects.filter(participant=participant).select_related("match")

    @classmethod
    def reset_all_points(cls):
        MatchPrediction.objects.all().update(points_earned=0)

    @classmethod
    def get_total_match_points(cls, participant):
        result = MatchPrediction.objects.filter(participant=participant).aggregate(
            total=Sum("points_earned")
        )
        return result["total"] or 0


class TournamentPredictionSelector(BaseSelector):
    model = TournamentPrediction

    @classmethod
    def get_by_participant(cls, participant):
        return TournamentPrediction.objects.filter(participant=participant).first()

    @classmethod
    def reset_all_points(cls):
        TournamentPrediction.objects.all().update(champion_points=0, top_scorer_points=0)

    @classmethod
    def get_total_tournament_points(cls, participant):
        pred = cls.get_by_participant(participant)
        if not pred:
            return 0
        return pred.champion_points + pred.top_scorer_points
