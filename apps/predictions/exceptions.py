from enum import Enum

from rest_framework import status

from utils.exceptions.base_exceptions import BaseAPIException


class PredictionErrorCode(Enum):
    PR00 = dict(
        code="PR00",
        message="An unexpected error occurred",
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
    PR01 = dict(code="PR01", message="Match prediction not found", status=status.HTTP_404_NOT_FOUND)
    PR02 = dict(
        code="PR02",
        message="Prediction cutoff has passed — match starts in less than 1 hour",
        status=status.HTTP_400_BAD_REQUEST,
    )
    PR03 = dict(
        code="PR03",
        message="Match is already finished",
        status=status.HTTP_400_BAD_REQUEST,
    )
    PR04 = dict(
        code="PR04",
        message="Tournament prediction deadline has passed",
        status=status.HTTP_400_BAD_REQUEST,
    )
    PR05 = dict(
        code="PR05",
        message="Tournament prediction not found",
        status=status.HTTP_404_NOT_FOUND,
    )
    PR06 = dict(
        code="PR06",
        message="Tournament configuration is not set up",
        status=status.HTTP_503_SERVICE_UNAVAILABLE,
    )


class PredictionException(BaseAPIException):
    def __init__(self, error_code: PredictionErrorCode, message: str = None):
        super().__init__(error_code, message)
