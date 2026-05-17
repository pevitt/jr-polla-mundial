from rest_framework.response import Response
from rest_framework.views import APIView

from ..serializers import ParticipantSerializer
from ..services import ParticipantService


class ParticipantListBaseView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        participants = ParticipantService.get_rankings()
        return Response(ParticipantSerializer(participants, many=True).data)


class ParticipantDetailBaseView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request, pk):
        participant = ParticipantService.get_by_id(pk)
        return Response(ParticipantSerializer(participant).data)

    def patch(self, request, pk):
        participant = ParticipantService.get_by_id(pk)
        serializer = ParticipantSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        participant = ParticipantService.update(participant, **serializer.validated_data)
        return Response(ParticipantSerializer(participant).data)
