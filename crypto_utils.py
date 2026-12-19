import base64
import hashlib
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def derive_key(pre_shared_key: str) -> bytes:
    """Derive a 256-bit (32-byte) AES key from a pre-shared passphrase."""
    return hashlib.sha256(pre_shared_key.encode("utf-8")).digest()


def encrypt_message(plaintext: str, key: bytes) -> str:
    """Encrypt a message with AES-256-GCM using a fresh 12-byte nonce (IV)."""
    aesgcm = AESGCM(key)
    nonce = os.urandom(12)  # Never reuse a nonce with the same key
    ciphertext = aesgcm.encrypt(nonce, plaintext.encode("utf-8"), None)
    payload = nonce + ciphertext
    return base64.b64encode(payload).decode("utf-8")


def decrypt_message(token: str, key: bytes) -> str:
    """Decrypt a base64-encoded AES-256-GCM payload."""
    payload = base64.b64decode(token.encode("utf-8"))
    nonce = payload[:12]
    ciphertext = payload[12:]
    aesgcm = AESGCM(key)
    plaintext = aesgcm.decrypt(nonce, ciphertext, None)
    return plaintext.decode("utf-8")