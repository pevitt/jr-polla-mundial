from rest_framework import serializers

from .models import MatchPrediction, TournamentPrediction


class MatchPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchPrediction
        fields = "__all__"
        read_only_fields = ["id", "points_earned", "created_at", "updated_at"]


class SubmitMatchPredictionSerializer(serializers.Serializer):
    home_score = serializers.IntegerField(min_value=0)
    away_score = serializers.IntegerField(min_value=0)


class TournamentPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TournamentPrediction
        fields = "__all__"
        read_only_fields = [
            "id",
            "champion_points",
            "top_scorer_points",
            "created_at",
            "updated_at",
        ]


class SubmitTournamentPredictionSerializer(serializers.Serializer):
    champion = serializers.CharField(max_length=100)
    top_scorer = serializers.CharField(max_length=100)
