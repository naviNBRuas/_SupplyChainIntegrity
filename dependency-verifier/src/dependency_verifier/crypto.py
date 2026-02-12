from __future__ import annotations

import base64

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import ed25519, rsa, ec, padding


def verify_signature(payload: bytes, signature_b64: str, public_key_pem: str) -> tuple[bool, str | None]:
    try:
        public_key = serialization.load_pem_public_key(public_key_pem.encode())
    except Exception as e:
        return False, f"invalid public key: {e}"

    try:
        signature = base64.b64decode(signature_b64)
    except Exception as e:
        return False, f"invalid base64 signature: {e}"

    try:
        if isinstance(public_key, ed25519.Ed25519PublicKey):
            public_key.verify(signature, payload)
        elif isinstance(public_key, rsa.RSAPublicKey):
            public_key.verify(
                signature,
                payload,
                padding.PKCS1v15(),
                hashes.SHA256()
            )
        elif isinstance(public_key, ec.EllipticCurvePublicKey):
            public_key.verify(
                signature,
                payload,
                ec.ECDSA(hashes.SHA256())
            )
        else:
            return False, f"unsupported key type: {type(public_key).__name__}"
        
        return True, None
    except InvalidSignature:
        return False, "signature check failed"
    except Exception as e:
        return False, f"verification error: {e}"