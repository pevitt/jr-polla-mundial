import pytest
from django.utils import timezone

from apps.predictions.exceptions import PredictionErrorCode, PredictionException
from apps.predictions.models import MatchPrediction
from apps.predictions.services import (
    MatchPredictionService,
    ScoringService,
    TournamentPredictionService,
)


@pytest.mark.django_db
class TestMatchPredictionService:

    def test_submit_creates_prediction(self, participant, match_scheduled):
        pred = MatchPredictionService.submit(participant, match_scheduled, 2, 1)
        assert pred.home_score == 2
        assert pred.away_score == 1
        assert pred.points_earned == 0

    def test_submit_updates_existing_prediction(self, participant, match_scheduled):
        MatchPredictionService.submit(participant, match_scheduled, 1, 0)
        pred = MatchPredictionService.submit(participant, match_scheduled, 3, 1)
        assert pred.home_score == 3
        assert (
            MatchPrediction.objects.filter(participant=participant, match=match_scheduled).count()
            == 1
        )

    def test_submit_rejected_after_cutoff(self, participant, match_scheduled):
        from apps.tournament.selectors import MatchSelector

        MatchSelector.update(
            match_scheduled,
            match_datetime=timezone.now() + timezone.timedelta(minutes=30),
        )
        with pytest.raises(PredictionException) as exc:
            MatchPredictionService.submit(participant, match_scheduled, 1, 0)
        assert exc.value.detail["code"] == PredictionErrorCode.PR02.value["code"]

    def test_submit_rejected_for_finished_match(self, participant, match_finished):
        with pytest.raises(PredictionException) as exc:
            MatchPredictionService.submit(participant, match_finished, 1, 0)
        assert exc.value.detail["code"] == PredictionErrorCode.PR03.value["code"]

    def test_calculate_points_exact_score(self, participant, match_finished):
        pred = MatchPrediction.objects.create(
            participant=participant, match=match_finished, home_score=2, away_score=1
        )
        MatchPredictionService.calculate_points_for_match(match_finished)
        pred.refresh_from_db()
        assert pred.points_earned == 3

    def test_calculate_points_correct_result(self, participant, match_finished):
        pred = MatchPrediction.objects.create(
            participant=participant, match=match_finished, home_score=3, away_score=0
        )
        MatchPredictionService.calculate_points_for_match(match_finished)
        pred.refresh_from_db()
        assert pred.points_earned == 1

    def test_calculate_points_wrong_result(self, participant, match_finished):
        pred = MatchPrediction.objects.create(
            participant=participant, match=match_finished, home_score=0, away_score=2
        )
        MatchPredictionService.calculate_points_for_match(match_finished)
        pred.refresh_from_db()
        assert pred.points_earned == 0


@pytest.mark.django_db
class TestTournamentPredictionService:

    def test_submit_creates_prediction(self, participant, tournament_config):
        pred = TournamentPredictionService.submit(participant, "Brasil", "Vinicius")
        assert pred.champion == "Brasil"
        assert pred.top_scorer == "Vinicius"

    def test_submit_updates_existing(self, participant, tournament_config):
        TournamentPredictionService.submit(participant, "Brasil", "Vinicius")
        pred = TournamentPredictionService.submit(participant, "Argentina", "Messi")
        assert pred.champion == "Argentina"
        from apps.predictions.models import TournamentPrediction

        assert TournamentPrediction.objects.filter(participant=participant).count() == 1

    def test_submit_rejected_after_deadline(self, participant, tournament_config):
        from apps.tournament.selectors import TournamentConfigSelector

        TournamentConfigSelector.update(
            tournament_config,
            prediction_deadline=timezone.now() - timezone.timedelta(hours=1),
        )
        with pytest.raises(PredictionException) as exc:
            TournamentPredictionService.submit(participant, "Brasil", "Vinicius")
        assert exc.value.detail["code"] == PredictionErrorCode.PR04.value["code"]

    def test_submit_rejected_without_config(self, participant):
        with pytest.raises(PredictionException) as exc:
            TournamentPredictionService.submit(participant, "Brasil", "Vinicius")
        assert exc.value.detail["code"] == PredictionErrorCode.PR06.value["code"]


@pytest.mark.django_db
class TestScoringService:

    def test_recalculate_all_updates_participant_points(
        self, participant, match_finished, tournament_config
    ):
        from apps.predictions.models import MatchPrediction

        MatchPrediction.objects.create(
            participant=participant, match=match_finished, home_score=2, away_score=1
        )
        from apps.tournament.selectors import TournamentConfigSelector

        TournamentConfigSelector.update(tournament_config, champion="Brasil", top_scorer="Neymar")
        from apps.predictions.models import TournamentPrediction

        TournamentPrediction.objects.create(
            participant=participant, champion="brasil", top_scorer="neymar"
        )
        ScoringService.recalculate_all()
        participant.refresh_from_db()
        assert participant.total_points == 3 + 7 + 7

    def test_recalculate_normalizes_accents(self, participant, tournament_config):
        from apps.tournament.selectors import TournamentConfigSelector

        TournamentConfigSelector.update(tournament_config, top_scorer="Mbappé")
        from apps.predictions.models import TournamentPrediction

        TournamentPrediction.objects.create(participant=participant, top_scorer="mbappe")
        ScoringService.recalculate_all()
        from apps.predictions.models import TournamentPrediction as TP

        pred = TP.objects.get(participant=participant)
        assert pred.top_scorer_points == 7

    def test_recalculate_resets_before_computing(self, participant, match_finished):
        from apps.predictions.models import MatchPrediction

        pred = MatchPrediction.objects.create(
            participant=participant,
            match=match_finished,
            home_score=0,
            away_score=3,
            points_earned=99,
        )
        ScoringService.recalculate_all()
        pred.refresh_from_db()
        assert pred.points_earned == 0
