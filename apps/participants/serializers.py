from rest_framework import serializers

from .models import Participant


class ParticipantSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)

    class Meta:
        model = Participant
        fields = [
            "id",
            "username",
            "full_name",
            "telegram_id",
            "is_active",
            "total_points",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "total_points", "created_at", "updated_at"]
