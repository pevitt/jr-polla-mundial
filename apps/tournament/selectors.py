from django.utils import timezone

from utils.selectors.base_selector import BaseSelector

from .models import Match, TournamentConfig


class MatchSelector(BaseSelector):
    model = Match

    @classmethod
    def get_by_external_id(cls, external_id: str):
        return Match.objects.filter(external_id=external_id).first()

    @classmethod
    def get_upcoming(cls):
        return Match.objects.filter(
            status=Match.Status.SCHEDULED,
            match_datetime__gte=timezone.now(),
        )

    @classmethod
    def get_finished_today(cls):
        today = timezone.now().date()
        return Match.objects.filter(
            status=Match.Status.FINISHED,
            match_datetime__date=today,
        )

    @classmethod
    def get_open_for_prediction(cls):
        cutoff = timezone.now() + timezone.timedelta(hours=1)
        return Match.objects.filter(
            status=Match.Status.SCHEDULED,
            match_datetime__gt=cutoff,
        )


class TournamentConfigSelector(BaseSelector):
    model = TournamentConfig

    @classmethod
    def get_config(cls):
        return TournamentConfig.objects.first()
