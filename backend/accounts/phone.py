"""Normalisation des numéros de téléphone sénégalais."""

import re

# Mobile sénégalais : 9 chiffres commençant par 70, 75, 76, 77 ou 78.
SENEGAL_MOBILE = re.compile(r"^7[05678]\d{7}$")


def normalize_phone(raw):
    """
    « +221 77 000 00 01 », « 00221770000001 » ou « 77-000-00-01 » → « 770000001 ».
    Renvoie None si le numéro n'est pas un mobile sénégalais valide.
    """
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("00221"):
        digits = digits[5:]
    elif digits.startswith("221") and len(digits) == 12:
        digits = digits[3:]
    return digits if SENEGAL_MOBILE.match(digits) else None
