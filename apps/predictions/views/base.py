from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from ..serializers import (
    MatchPredictionSerializer,
    SubmitMatchPredictionSerializer,
    SubmitTournamentPredictionSerializer,
    TournamentPredictionSerializer,
)
from ..services import MatchPredictionService, TournamentPredictionService


class MatchPredictionListBaseView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        predictions = MatchPredictionService.get_all()
        return Response(MatchPredictionSerializer(predictions, many=True).data)


class MatchPredictionSubmitBaseView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, participant_id, match_id):
        from apps.participants.services import ParticipantService
        from apps.tournament.services import MatchService

        serializer = SubmitMatchPredictionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        participant = ParticipantService.get_by_id(participant_id)
        match = MatchService.get_by_id(match_id)
        prediction = MatchPredictionService.submit(
            participant=participant,
            match=match,
            **serializer.validated_data,
        )
        return Response(MatchPredictionSerializer(prediction).data, status=status.HTTP_200_OK)


class TournamentPredictionSubmitBaseView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request, participant_id):
        from apps.participants.services import ParticipantService

        serializer = SubmitTournamentPredictionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        participant = ParticipantService.get_by_id(participant_id)
        prediction = TournamentPredictionService.submit(
            participant=participant,
            **serializer.validated_data,
        )
        return Response(TournamentPredictionSerializer(prediction).data, status=status.HTTP_200_OK)
