from unittest import mock

import cloudinary
import cloudinary.exceptions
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


class CleanCloudinaryUrlTests(SimpleTestCase):
    def test_common_paste_mistakes_are_fixed(self):
        from config.settings import clean_cloudinary_url

        expected = "cloudinary://123:abc@demo"
        for raw in [
            "cloudinary://123:abc@demo",
            "CLOUDINARY_URL=cloudinary://123:abc@demo",
            '"cloudinary://123:abc@demo"',
            "  cloudinary://123:abc@demo \n",
            "CLOUDINARY_URL='cloudinary://123:abc@demo'",
        ]:
            self.assertEqual(clean_cloudinary_url(raw), expected, raw)

    def test_empty(self):
        from config.settings import clean_cloudinary_url

        self.assertEqual(clean_cloudinary_url(None), "")
        self.assertEqual(clean_cloudinary_url("   "), "")


class PhotoStorageErrorTests(SimpleTestCase):
    @mock.patch("cloudinary.uploader.upload", side_effect=cloudinary.exceptions.AuthorizationRequired("Invalid api_key"))
    def test_upload_refused_becomes_photo_storage_error(self, upload):
        from config.cloudinary_storage import PhotoStorageError

        cloudinary.config(cloud_name="demo-cloud", api_key="k", api_secret="s")
        with self.assertRaises(PhotoStorageError):
            CloudinaryMediaStorage().save("reports/x.jpg", ContentFile(b"image", name="x.jpg"))
