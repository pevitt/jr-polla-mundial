from rest_framework import serializers

from .models import Match, TournamentConfig


class MatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Match
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]


class TournamentConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = TournamentConfig
        fields = "__all__"
        read_only_fields = ["id", "created_at", "updated_at"]
