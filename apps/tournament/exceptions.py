from enum import Enum

from rest_framework import status

from utils.exceptions.base_exceptions import BaseAPIException


class TournamentErrorCode(Enum):
    T00 = dict(
        code="T00",
        message="An unexpected error occurred",
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
    T01 = dict(code="T01", message="Match not found", status=status.HTTP_404_NOT_FOUND)
    T02 = dict(code="T02", message="Error creating match", status=status.HTTP_400_BAD_REQUEST)
    T03 = dict(code="T03", message="Error updating match", status=status.HTTP_400_BAD_REQUEST)
    T04 = dict(code="T04", message="Tournament config not found", status=status.HTTP_404_NOT_FOUND)
    T05 = dict(
        code="T05",
        message="Tournament config already exists",
        status=status.HTTP_400_BAD_REQUEST,
    )
    T06 = dict(
        code="T06",
        message="Error importing matches from external API",
        status=status.HTTP_502_BAD_GATEWAY,
    )
    T07 = dict(
        code="T07",
        message="Error updating results from external API",
        status=status.HTTP_502_BAD_GATEWAY,
    )


class TournamentException(BaseAPIException):
    def __init__(self, error_code: TournamentErrorCode, message: str = None):
        super().__init__(error_code, message)
