from rest_framework.permissions import BasePermission


class IsPhoneVerified(BasePermission):
    message = "Vérifiez votre numéro de téléphone avant de signaler."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.phone_verified)


class CanReport(BasePermission):
    """Signaler sans compte est permis ; un compte connecté doit avoir vérifié son numéro."""

    message = IsPhoneVerified.message

    def has_permission(self, request, view):
        user = request.user
        return not (user and user.is_authenticated) or user.phone_verified


class IsReporterOrMunicipal(BasePermission):
    """Le dossier complet n'est visible que de son auteur et de l'équipe municipale."""

    def has_object_permission(self, request, view, report):
        return report.reporter_id == request.user.id or request.user.is_municipal


class IsMunicipal(BasePermission):
    message = "Réservé à l'équipe municipale."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_municipal)
