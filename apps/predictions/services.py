import unicodedata

from decouple import config
from django.utils import timezone

from apps.participants.selectors import ParticipantSelector
from apps.tournament.models import Match
from apps.tournament.selectors import MatchSelector, TournamentConfigSelector
from utils.services.base_service import BaseService

from .exceptions import PredictionErrorCode, PredictionException
from .models import MatchPrediction, TournamentPrediction
from .selectors import MatchPredictionSelector, TournamentPredictionSelector

POINTS_EXACT = config("POINTS_EXACT", cast=int, default=3)
POINTS_RESULT = config("POINTS_RESULT", cast=int, default=1)
POINTS_CHAMPION = config("POINTS_CHAMPION", cast=int, default=7)
POINTS_TOP_SCORER = config("POINTS_TOP_SCORER", cast=int, default=7)


def _normalize(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", text.lower().strip())
    return "".join(c for c in nfkd if not unicodedata.combining(c))


def _score_match(prediction: MatchPrediction, match: Match) -> int:
    if prediction.home_score == match.home_score and prediction.away_score == match.away_score:
        return POINTS_EXACT
    pred_result = (prediction.home_score > prediction.away_score) - (
        prediction.home_score < prediction.away_score
    )
    real_result = (match.home_score > match.away_score) - (match.home_score < match.away_score)
    if pred_result == real_result:
        return POINTS_RESULT
    return 0


class MatchPredictionService(BaseService):

    @classmethod
    def create(cls, **kwargs):
        return MatchPredictionSelector.create(**kwargs)

    @classmethod
    def update(cls, instance, **kwargs):
        return MatchPredictionSelector.update(instance, **kwargs)

    @classmethod
    def delete(cls, instance):
        return MatchPredictionSelector.delete(instance)

    @classmethod
    def get_by_id(cls, id):
        pred = MatchPredictionSelector.get_by_id(id)
        if not pred:
            raise PredictionException(PredictionErrorCode.PR01)
        return pred

    @classmethod
    def get_all(cls):
        return MatchPredictionSelector.get_all()

    @classmethod
    def get_by_filters(cls, **filters):
        return MatchPredictionSelector.filter(**filters)

    @classmethod
    def submit(cls, participant, match, home_score: int, away_score: int):
        if match.status == Match.Status.FINISHED:
            raise PredictionException(PredictionErrorCode.PR03)
        cutoff = match.match_datetime - timezone.timedelta(hours=1)
        if timezone.now() >= cutoff:
            raise PredictionException(PredictionErrorCode.PR02)
        existing = MatchPredictionSelector.get_by_participant_and_match(participant, match)
        if existing:
            return MatchPredictionSelector.update(
                existing, home_score=home_score, away_score=away_score
            )
        return MatchPredictionSelector.create(
            participant=participant,
            match=match,
            home_score=home_score,
            away_score=away_score,
        )

    @classmethod
    def calculate_points_for_match(cls, match: Match):
        if match.home_score is None or match.away_score is None:
            return
        predictions = MatchPredictionSelector.get_by_match(match)
        for pred in predictions:
            points = _score_match(pred, match)
            MatchPredictionSelector.update(pred, points_earned=points)

    @classmethod
    def get_by_participant(cls, participant):
        return MatchPredictionSelector.get_by_participant(participant)


class TournamentPredictionService(BaseService):

    @classmethod
    def create(cls, **kwargs):
        return TournamentPredictionSelector.create(**kwargs)

    @classmethod
    def update(cls, instance, **kwargs):
        return TournamentPredictionSelector.update(instance, **kwargs)

    @classmethod
    def delete(cls, instance):
        return TournamentPredictionSelector.delete(instance)

    @classmethod
    def get_by_id(cls, id):
        pred = TournamentPredictionSelector.get_by_id(id)
        if not pred:
            raise PredictionException(PredictionErrorCode.PR05)
        return pred

    @classmethod
    def get_all(cls):
        return TournamentPredictionSelector.get_all()

    @classmethod
    def get_by_filters(cls, **filters):
        return TournamentPredictionSelector.filter(**filters)

    @classmethod
    def submit(cls, participant, champion: str, top_scorer: str):
        config_obj = TournamentConfigSelector.get_config()
        if not config_obj:
            raise PredictionException(PredictionErrorCode.PR06)
        if timezone.now() >= config_obj.prediction_deadline:
            raise PredictionException(PredictionErrorCode.PR04)
        existing = TournamentPredictionSelector.get_by_participant(participant)
        if existing:
            return TournamentPredictionSelector.update(
                existing, champion=champion, top_scorer=top_scorer
            )
        return TournamentPredictionSelector.create(
            participant=participant, champion=champion, top_scorer=top_scorer
        )

    @classmethod
    def get_by_participant(cls, participant):
        return TournamentPredictionSelector.get_by_participant(participant)

    @classmethod
    def submit_champion(cls, participant, champion: str):
        config_obj = TournamentConfigSelector.get_config()
        if not config_obj:
            raise PredictionException(PredictionErrorCode.PR06)
        if timezone.now() >= config_obj.prediction_deadline:
            raise PredictionException(PredictionErrorCode.PR04)
        existing = TournamentPredictionSelector.get_by_participant(participant)
        if existing:
            return TournamentPredictionSelector.update(existing, champion=champion)
        return TournamentPredictionSelector.create(
            participant=participant, champion=champion, top_scorer=""
        )

    @classmethod
    def submit_top_scorer(cls, participant, top_scorer: str):
        config_obj = TournamentConfigSelector.get_config()
        if not config_obj:
            raise PredictionException(PredictionErrorCode.PR06)
        if timezone.now() >= config_obj.prediction_deadline:
            raise PredictionException(PredictionErrorCode.PR04)
        existing = TournamentPredictionSelector.get_by_participant(participant)
        if existing:
            return TournamentPredictionSelector.update(existing, top_scorer=top_scorer)
        return TournamentPredictionSelector.create(
            participant=participant, champion="", top_scorer=top_scorer
        )


class ScoringService:

    @classmethod
    def recalculate_all(cls):
        MatchPredictionSelector.reset_all_points()
        TournamentPredictionSelector.reset_all_points()

        finished_matches = MatchSelector.filter(
            status=Match.Status.FINISHED,
            home_score__isnull=False,
            away_score__isnull=False,
        )
        for match in finished_matches:
            MatchPredictionService.calculate_points_for_match(match)

        config_obj = TournamentConfigSelector.get_config()
        if config_obj:
            cls._score_tournament_predictions(config_obj)

        cls._update_all_participant_totals()

    @classmethod
    def _score_tournament_predictions(cls, config_obj):
        for pred in TournamentPrediction.objects.all():
            champion_pts = 0
            top_scorer_pts = 0
            if config_obj.champion and pred.champion:
                if _normalize(pred.champion) == _normalize(config_obj.champion):
                    champion_pts = POINTS_CHAMPION
            if config_obj.top_scorer and pred.top_scorer:
                if _normalize(pred.top_scorer) == _normalize(config_obj.top_scorer):
                    top_scorer_pts = POINTS_TOP_SCORER
            TournamentPredictionSelector.update(
                pred, champion_points=champion_pts, top_scorer_points=top_scorer_pts
            )

    @classmethod
    def _update_all_participant_totals(cls):
        for participant in ParticipantSelector.get_all():
            match_pts = MatchPredictionSelector.get_total_match_points(participant)
            tournament_pts = TournamentPredictionSelector.get_total_tournament_points(participant)
            ParticipantSelector.update(participant, total_points=match_pts + tournament_pts)
