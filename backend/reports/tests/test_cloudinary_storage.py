from unittest import mock

import cloudinary
from django.core.files.base import ContentFile
from django.test import SimpleTestCase

from config.cloudinary_storage import CloudinaryMediaStorage


class CloudinaryStorageTests(SimpleTestCase):
    def setUp(self):
        cloudinary.config(cloud_name="demo-cloud", api_key="k", api_secret="s")
        self.storage = CloudinaryMediaStorage(folder="jokkocite")

    @mock.patch("cloudinary.uploader.upload")
    def test_save_uploads_under_folder_and_keeps_extension(self, upload):
        upload.return_value = {"public_id": "jokkocite/reports/2026/10/abc", "format": "jpg"}
        name = self.storage.save("reports/2026/10/abc.jpg", ContentFile(b"image", name="abc.jpg"))
        self.assertEqual(name, "jokkocite/reports/2026/10/abc.jpg")
        self.assertEqual(upload.call_args.kwargs["public_id"], "jokkocite/reports/2026/10/abc")

    def test_url_is_https_cloudinary(self):
        url = self.storage.url("jokkocite/reports/2026/10/abc.jpg")
        self.assertTrue(url.startswith("https://res.cloudinary.com/demo-cloud/image/upload/"))
        self.assertTrue(url.endswith("jokkocite/reports/2026/10/abc.jpg"))

    @mock.patch("cloudinary.uploader.destroy")
    def test_delete(self, destroy):
        self.storage.delete("jokkocite/reports/2026/10/abc.jpg")
        destroy.assert_called_once_with("jokkocite/reports/2026/10/abc", resource_type="image")
