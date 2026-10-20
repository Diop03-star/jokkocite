"""Utilisateurs : citoyens, agents municipaux et administrateurs, identifiés par leur téléphone."""

from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, phone, password=None, **extra_fields):
        if not phone:
            raise ValueError("Le numéro de téléphone est obligatoire.")
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone, password=None, **extra_fields):
        extra_fields.setdefault("role", User.Role.ADMIN)
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("phone_verified", True)
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        CITIZEN = "citizen", "Citoyen"
        AGENT = "agent", "Agent municipal"
        ADMIN = "admin", "Administrateur communal"

    full_name = models.CharField("prénom et nom", max_length=150)
    phone = models.CharField("téléphone", max_length=20, unique=True)
    role = models.CharField("rôle", max_length=10, choices=Role.choices, default=Role.CITIZEN)
    commune = models.ForeignKey(
        "communes.Commune", on_delete=models.SET_NULL, null=True, blank=True, related_name="users"
    )
    service = models.ForeignKey(
        "communes.Service",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="agents",
        help_text="Service de rattachement d'un agent.",
    )
    phone_verified = models.BooleanField("téléphone vérifié", default=False)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        verbose_name = "utilisateur"

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    @property
    def first_name(self):
        return self.full_name.split(" ")[0] if self.full_name else ""

    @property
    def is_municipal(self):
        """Agent ou administrateur : accès à l'espace mairie."""
        return self.role in (self.Role.AGENT, self.Role.ADMIN)


class PhoneVerification(models.Model):
    """Code SMS envoyé pour vérifier un numéro (stocké haché, valable 10 minutes)."""

    MAX_ATTEMPTS = 5

    phone = models.CharField(max_length=20, db_index=True)
    code_hash = models.CharField(max_length=128)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)

    class Meta:
        verbose_name = "vérification de téléphone"
        ordering = ["-created_at"]
