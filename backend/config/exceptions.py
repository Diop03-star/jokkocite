"""Transforme les erreurs techniques connues en messages compréhensibles pour l'utilisateur."""

import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

from .cloudinary_storage import PhotoStorageError

logger = logging.getLogger(__name__)


def api_exception_handler(exc, context):
    if isinstance(exc, PhotoStorageError):
        # Visible dans les journaux Render pour diagnostiquer (clé Cloudinary, quota…).
        logger.error("Envoi de photo vers Cloudinary refusé : %s", exc)
        return Response(
            {"detail": "Le stockage des photos est indisponible pour le moment. Réessayez dans quelques minutes."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )
    return exception_handler(exc, context)
