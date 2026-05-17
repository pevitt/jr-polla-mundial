from rest_framework_api_key.permissions import HasAPIKey

from .base import ParticipantDetailBaseView, ParticipantListBaseView


class ParticipantListView(ParticipantListBaseView):
    permission_classes = [HasAPIKey]


class ParticipantDetailView(ParticipantDetailBaseView):
    permission_classes = [HasAPIKey]
