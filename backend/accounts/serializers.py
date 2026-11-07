from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .phone import normalize_phone

INVALID_PHONE = "Numéro invalide. Exemple : 77 123 45 67."


class PhoneField(serializers.CharField):
    """Accepte « +221 77 … » ou « 77 … » et renvoie le format « 77xxxxxxx »."""

    def to_internal_value(self, data):
        phone = normalize_phone(super().to_internal_value(data))
        if phone is None:
            raise serializers.ValidationError(INVALID_PHONE)
        return phone


class UserSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = ["id", "full_name", "first_name", "phone", "role", "phone_verified"]
        read_only_fields = fields


def tokens_for(user):
    refresh = RefreshToken.for_user(user)
    return {"access": str(refresh.access_token), "refresh": str(refresh), "user": UserSerializer(user).data}


class RegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=150, min_length=2)
    phone = PhoneField()
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    def validate_full_name(self, value):
        return " ".join(value.split())

    def validate_phone(self, value):
        if User.objects.filter(phone=value, phone_verified=True).exists():
            raise serializers.ValidationError("Ce numéro a déjà un compte. Connectez-vous.")
        return value

    def validate_password(self, value):
        validate_password(value)
        return value

    def save(self):
        data = self.validated_data
        # Un compte non vérifié peut être recréé (ex. code jamais reçu).
        user, _ = User.objects.update_or_create(
            phone=data["phone"],
            defaults={"full_name": data["full_name"], "role": User.Role.CITIZEN, "phone_verified": False},
        )
        user.set_password(data["password"])
        user.save()
        return user


class VerifyPhoneSerializer(serializers.Serializer):
    phone = PhoneField()
    code = serializers.RegexField(r"^\d{6}$", error_messages={"invalid": "Le code contient 6 chiffres."})
    # « Suivre mon dossier » : le nom saisi avec le numéro, enregistré une fois le code vérifié.
    full_name = serializers.CharField(max_length=150, min_length=2, required=False)

    def validate_full_name(self, value):
        return " ".join(value.split())


class PhoneStartSerializer(serializers.Serializer):
    phone = PhoneField()
    full_name = serializers.CharField(max_length=150, min_length=2)

    def validate_full_name(self, value):
        return " ".join(value.split())


class ResendCodeSerializer(serializers.Serializer):
    phone = PhoneField()


class LoginSerializer(TokenObtainPairSerializer):
    """Connexion par téléphone + mot de passe ; renvoie aussi le profil."""

    default_error_messages = {"no_active_account": "Téléphone ou mot de passe incorrect."}

    def validate(self, attrs):
        attrs[self.username_field] = normalize_phone(attrs.get(self.username_field)) or ""
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
