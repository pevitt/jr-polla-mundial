from django.utils import timezone

from utils.integrations.football_data.client import FootballDataClient
from utils.services.base_service import BaseService

from .exceptions import TournamentErrorCode, TournamentException
from .models import Match
from .selectors import MatchSelector, TournamentConfigSelector


class MatchService(BaseService):

    @classmethod
    def create(cls, **kwargs):
        return MatchSelector.create(**kwargs)

    @classmethod
    def update(cls, instance, **kwargs):
        return MatchSelector.update(instance, **kwargs)

    @classmethod
    def delete(cls, instance):
        return MatchSelector.delete(instance)

    @classmethod
    def get_by_id(cls, id):
        match = MatchSelector.get_by_id(id)
        if not match:
            raise TournamentException(TournamentErrorCode.T01)
        return match

    @classmethod
    def get_all(cls):
        return MatchSelector.get_all()

    @classmethod
    def get_by_filters(cls, **filters):
        return MatchSelector.filter(**filters)

    @classmethod
    def get_upcoming(cls):
        return MatchSelector.get_upcoming()

    @classmethod
    def get_open_for_prediction(cls):
        return MatchSelector.get_open_for_prediction()

    @classmethod
    def get_by_external_id(cls, external_id: str):
        match = MatchSelector.get_by_external_id(external_id)
        if not match:
            raise TournamentException(TournamentErrorCode.T01)
        return match

    @classmethod
    def import_from_api(cls) -> int:
        matches = FootballDataClient.get_world_cup_matches()
        created = 0
        for data in matches:
            if not data.get("home_team") or not data.get("away_team"):
                continue
            match_datetime = data.pop("match_datetime")
            external_id = data["external_id"]
            existing = MatchSelector.get_by_external_id(external_id)
            if existing:
                MatchSelector.update(existing, match_datetime=match_datetime, **data)
            else:
                MatchSelector.create(match_datetime=match_datetime, **data)
                created += 1
        return created

    @classmethod
    def update_today_results(cls) -> int:
        today = timezone.now().date()
        results = FootballDataClient.get_finished_matches_for_date(today)
        updated = 0
        for data in results:
            match = MatchSelector.get_by_external_id(data["external_id"])
            if not match:
                continue
            if match.status == Match.Status.FINISHED:
                continue
            cls.record_result(match, data["home_score"], data["away_score"])
            updated += 1
        return updated

    @classmethod
    def record_result(cls, match: Match, home_score: int, away_score: int):
        if match.status == Match.Status.FINISHED:
            return match
        return MatchSelector.update(
            match,
            home_score=home_score,
            away_score=away_score,
            status=Match.Status.FINISHED,
        )


class TournamentConfigService(BaseService):

    @classmethod
    def create(cls, **kwargs):
        if TournamentConfigSelector.get_config():
            raise TournamentException(TournamentErrorCode.T05)
        return TournamentConfigSelector.create(**kwargs)

    @classmethod
    def update(cls, instance, **kwargs):
        return TournamentConfigSelector.update(instance, **kwargs)

    @classmethod
    def delete(cls, instance):
        return TournamentConfigSelector.delete(instance)

    @classmethod
    def get_by_id(cls, id):
        config = TournamentConfigSelector.get_by_id(id)
        if not config:
            raise TournamentException(TournamentErrorCode.T04)
        return config

    @classmethod
    def get_all(cls):
        return TournamentConfigSelector.get_all()

    @classmethod
    def get_by_filters(cls, **filters):
        return TournamentConfigSelector.filter(**filters)

    @classmethod
    def get_config(cls):
        config = TournamentConfigSelector.get_config()
        if not config:
            raise TournamentException(TournamentErrorCode.T04)
        return config
