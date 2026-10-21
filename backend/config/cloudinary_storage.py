"""
Stockage des photos sur Cloudinary (activé quand CLOUDINARY_URL est défini).

Le disque de Render est effacé à chaque déploiement : les photos doivent vivre ailleurs.
Le nom enregistré en base reste lisible, ex. « jokkocite/reports/2026/10/<uuid>.jpg ».
"""

import os
from pathlib import PurePosixPath

import cloudinary
import cloudinary.exceptions
import cloudinary.uploader
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible


class PhotoStorageError(Exception):
    """L'envoi d'une photo vers Cloudinary a échoué."""


@deconstructible
class CloudinaryMediaStorage(Storage):
    def __init__(self, folder=None):
        self.folder = (folder if folder is not None else os.getenv("CLOUDINARY_FOLDER", "jokkocite")).strip("/")

    def _public_id(self, name):
        """« reports/…/abc.jpg » → « jokkocite/reports/…/abc » (Cloudinary gère l'extension à part)."""
        path = str(PurePosixPath(name).with_suffix(""))
        if self.folder and not path.startswith(f"{self.folder}/"):
            path = f"{self.folder}/{path}"
        return path

    def _save(self, name, content):
        file = getattr(content, "file", content)
        file.seek(0)
        try:
            result = cloudinary.uploader.upload(
                file,
                public_id=self._public_id(name),
                resource_type="image",
                overwrite=False,
            )
        except cloudinary.exceptions.Error as error:
            # Clé refusée, quota dépassé, Cloudinary injoignable… : message clair plutôt qu'une erreur 500.
            raise PhotoStorageError(str(error)) from error
        return f"{result['public_id']}.{result['format']}"

    def url(self, name):
        path = PurePosixPath(name)
        return cloudinary.CloudinaryImage(str(path.with_suffix(""))).build_url(
            secure=True, format=path.suffix.lstrip(".") or None
        )

    def _open(self, name, mode="rb"):
        """Relit une photo déjà envoyée (ex. pour la réanalyser avec l'IA)."""
        import urllib.request

        from django.core.files.base import ContentFile

        with urllib.request.urlopen(self.url(name), timeout=15) as response:
            return ContentFile(response.read(), name=name)

    def exists(self, name):
        # Les noms contiennent un identifiant aléatoire : pas de collision possible.
        return False

    def delete(self, name):
        cloudinary.uploader.destroy(self._public_id(name), resource_type="image")
