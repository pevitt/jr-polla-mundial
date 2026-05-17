from django.urls import path

from apps.participants.views.api import ParticipantDetailView, ParticipantListView

urlpatterns = [
    path("", ParticipantListView.as_view(), name="participant-list"),
    path("<uuid:pk>/", ParticipantDetailView.as_view(), name="participant-detail"),
]
