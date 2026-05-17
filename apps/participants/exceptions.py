from enum import Enum

from rest_framework import status

from utils.exceptions.base_exceptions import BaseAPIException


class ParticipantErrorCode(Enum):
    P00 = dict(
        code="P00",
        message="An unexpected error occurred",
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
    P01 = dict(code="P01", message="Participant not found", status=status.HTTP_404_NOT_FOUND)
    P02 = dict(code="P02", message="Error creating participant", status=status.HTTP_400_BAD_REQUEST)
    P03 = dict(code="P03", message="Error updating participant", status=status.HTTP_400_BAD_REQUEST)
    P04 = dict(
        code="P04",
        message="Telegram ID already linked to another participant",
        status=status.HTTP_409_CONFLICT,
    )
    P05 = dict(
        code="P05",
        message="Participant is not active",
        status=status.HTTP_403_FORBIDDEN,
    )


class ParticipantException(BaseAPIException):
    def __init__(self, error_code: ParticipantErrorCode, message: str = None):
        super().__init__(error_code, message)
