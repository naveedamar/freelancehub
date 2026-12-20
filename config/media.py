"""Private profile pictures. Never return provider URLs to the browser."""
from uuid import uuid4
from urllib.request import urlopen

from django.core.files.base import ContentFile
from django.core.files.storage import Storage


class UploadUnavailable(OSError):
    pass


class DisabledStorage(Storage):
    def _open(self, name, mode="rb"):
        raise FileNotFoundError

    def save(self, name, content, max_length=None):
        raise UploadUnavailable


class CloudinaryStorage(Storage):
    def get_available_name(self, name, max_length=None):
        return f"avatars/{uuid4().hex}.jpg"

    def _save(self, name, content):
        from cloudinary import uploader

        try:
            content.seek(0)
            result = uploader.upload(
                content, public_id=name.removesuffix(".jpg"), resource_type="image",
                type="authenticated", overwrite=False, timeout=12,
            )
            if result.get("public_id") != name.removesuffix(".jpg") or result.get("existing"):
                raise UploadUnavailable
        except Exception:
            # Provider error bodies can include details unsuitable for the UI.
            raise UploadUnavailable from None
        return name

    def _open(self, name, mode="rb"):
        from cloudinary.utils import cloudinary_url

        try:
            url, _ = cloudinary_url(name.removesuffix(".jpg"), format="jpg",
                                    type="authenticated", sign_url=True, secure=True)
            with urlopen(url, timeout=10) as response:
                data = response.read(2_000_001)
            if len(data) > 2_000_000 or not data.startswith(b"\xff\xd8"):
                raise FileNotFoundError
            return ContentFile(data, name=name)
        except Exception:
            raise FileNotFoundError from None
