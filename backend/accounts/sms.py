"""
Envoi et vérification des codes SMS.

En mode démo (DEMO_MODE=true), le code est toujours 123456 et aucun SMS n'est envoyé.
Pour brancher un vrai fournisseur, il suffit de compléter `_send_sms`.
"""

import logging
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.utils import timezone

from .models import PhoneVerification

logger = logging.getLogger(__name__)

DEMO_CODE = "123456"
CODE_VALIDITY = timedelta(minutes=10)


def _send_sms(phone, message):
    # Fournisseur réel à brancher ici (Orange SMS API, Twilio…).
    raise NotImplementedError("Aucun fournisseur SMS configuré : activez DEMO_MODE.")


def send_verification_code(phone):
    code = DEMO_CODE if settings.DEMO_MODE else f"{secrets.randbelow(1_000_000):06d}"
    PhoneVerification.objects.filter(phone=phone, used=False).update(used=True)
    PhoneVerification.objects.create(
        phone=phone,
        code_hash=make_password(code),
        expires_at=timezone.now() + CODE_VALIDITY,
    )
    if settings.DEMO_MODE:
        logger.info("Mode démo : code SMS pour %s = %s", phone, code)
    else:
        _send_sms(phone, f"JokkoCité : votre code de vérification est {code}")


def check_verification_code(phone, code):
    """Vrai si le code est bon. Chaque essai compte ; le code n'est utilisable qu'une fois."""
    verification = PhoneVerification.objects.filter(
        phone=phone, used=False, expires_at__gt=timezone.now()
    ).first()
    if verification is None or verification.attempts >= PhoneVerification.MAX_ATTEMPTS:
        return False

    verification.attempts += 1
    if check_password(code, verification.code_hash):
        verification.used = True
    verification.save(update_fields=["attempts", "used"])
    return verification.used
