import pytest

from apps.tournament.exceptions import TournamentErrorCode, TournamentException
from apps.tournament.models import Match
from apps.tournament.services import MatchService, TournamentConfigService


@pytest.mark.django_db
class TestMatchService:

    def test_create_match(self, match_data):
        match = MatchService.create(**match_data)
        assert match.home_team == "Brasil"
        assert match.status == Match.Status.SCHEDULED

    def test_get_by_id(self, match):
        result = MatchService.get_by_id(match.id)
        assert result.id == match.id

    def test_get_by_id_not_found(self):
        import uuid

        with pytest.raises(TournamentException) as exc:
            MatchService.get_by_id(uuid.uuid4())
        assert exc.value.detail["code"] == TournamentErrorCode.T01.value["code"]

    def test_record_result(self, match):
        updated = MatchService.record_result(match, home_score=2, away_score=1)
        assert updated.home_score == 2
        assert updated.away_score == 1
        assert updated.status == Match.Status.FINISHED

    def test_record_result_already_finished(self, match):
        MatchService.record_result(match, home_score=1, away_score=0)
        result = MatchService.record_result(match, home_score=3, away_score=0)
        assert result.home_score == 1


@pytest.mark.django_db
class TestTournamentConfigService:

    def test_create_config(self):
        from django.utils import timezone

        config = TournamentConfigService.create(
            prediction_deadline=timezone.now() + timezone.timedelta(days=1)
        )
        assert config.champion is None
        assert config.top_scorer is None

    def test_singleton_enforced(self, tournament_config):
        from django.utils import timezone

        with pytest.raises(TournamentException) as exc:
            TournamentConfigService.create(
                prediction_deadline=timezone.now() + timezone.timedelta(days=1)
            )
        assert exc.value.detail["code"] == TournamentErrorCode.T05.value["code"]

    def test_get_config(self, tournament_config):
        config = TournamentConfigService.get_config()
        assert config.id == tournament_config.id

    def test_get_config_not_found(self):
        with pytest.raises(TournamentException) as exc:
            TournamentConfigService.get_config()
        assert exc.value.detail["code"] == TournamentErrorCode.T04.value["code"]

    def test_update_official_results(self, tournament_config):
        updated = TournamentConfigService.update(
            tournament_config, champion="Brasil", top_scorer="Vinicius Jr"
        )
        assert updated.champion == "Brasil"
        assert updated.top_scorer == "Vinicius Jr"
