"""
CivicResolve AI — AES-256 Encryption Utilities
Government-grade encryption for complaint data, PII protection, and data minimization.
"""
import base64
import hashlib
import os
import re
import json
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

# Derive a 256-bit AES key from passphrase
def _derive_key(passphrase: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480000,
    )
    return kdf.derive(passphrase.encode())

class CryptoEngine:
    """AES-256-GCM encryption engine for CivicResolve data protection."""

    def __init__(self, passphrase: str, salt: bytes):
        self._key = _derive_key(passphrase, salt)
        self._aesgcm = AESGCM(self._key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt plaintext string → base64-encoded ciphertext."""
        if not plaintext:
            return ""
        nonce = os.urandom(12)  # 96-bit nonce for GCM
        ct = self._aesgcm.encrypt(nonce, plaintext.encode('utf-8'), None)
        # Prepend nonce to ciphertext and base64 encode
        return base64.b64encode(nonce + ct).decode('utf-8')

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt base64-encoded ciphertext → plaintext string."""
        if not ciphertext:
            return ""
        raw = base64.b64decode(ciphertext)
        nonce = raw[:12]
        ct = raw[12:]
        plaintext = self._aesgcm.decrypt(nonce, ct, None)
        return plaintext.decode('utf-8')

    def encrypt_json(self, data: dict) -> str:
        """Encrypt a dictionary as JSON string."""
        return self.encrypt(json.dumps(data))

    def decrypt_json(self, ciphertext: str) -> dict:
        """Decrypt ciphertext back to dictionary."""
        return json.loads(self.decrypt(ciphertext))


def hash_pii(data: str) -> str:
    """One-way SHA-256 hash for PII fields (irreversible for privacy)."""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()


# ─── PII Stripping (Data Minimization) ────────────────────────
PII_PATTERNS = [
    # Indian Aadhaar-like numbers (12 digits)
    (r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[AADHAAR_REDACTED]'),
    # Phone numbers (10-digit Indian format)
    (r'\b(?:\+91[-\s]?)?[6-9]\d{9}\b', '[PHONE_REDACTED]'),
    # Email addresses
    (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL_REDACTED]'),
    # PAN card numbers
    (r'\b[A-Z]{5}\d{4}[A-Z]\b', '[PAN_REDACTED]'),
    # Names preceded by common prefixes (Mr., Mrs., Shri, etc.)
    (r'\b(?:Mr\.|Mrs\.|Ms\.|Shri|Smt\.?|Dr\.?)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*', '[NAME_REDACTED]'),
    # Pincode
    (r'\b\d{6}\b', '[PINCODE_REDACTED]'),
]

def strip_pii(text: str) -> str:
    """Remove personally identifiable information before AI processing.
    Implements data minimization principle from DPDP Act."""
    cleaned = text
    for pattern, replacement in PII_PATTERNS:
        cleaned = re.sub(pattern, replacement, cleaned)
    return cleaned


def mask_for_display(text: str, visible_chars: int = 4) -> str:
    """Partially mask sensitive data for UI display."""
    if len(text) <= visible_chars:
        return '*' * len(text)
    return text[:visible_chars] + '*' * (len(text) - visible_chars)
