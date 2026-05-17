from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import MatchSerializer
from .services import MatchService


class MatchListView(APIView):
    def get(self, request):
        matches = MatchService.get_all()
        return Response(MatchSerializer(matches, many=True).data)
