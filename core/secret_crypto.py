"""Authenticated encryption for admin-entered secrets.
Key derived from Django SECRET_KEY; ciphertext only in DB."""
import base64, hashlib
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings

def _fernet():
    digest=hashlib.sha256(settings.SECRET_KEY.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(digest))

def encrypt_secret(value):
    return _fernet().encrypt(value.encode()).decode() if value else ""

def decrypt_secret(value):
    if not value: return ""
    try: return _fernet().decrypt(value.encode()).decode()
    except (InvalidToken, ValueError): return ""
