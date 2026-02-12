import base64
import pytest
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.primitives.asymmetric import rsa, ec, padding, dsa
from dependency_verifier.crypto import verify_signature

def test_verify_signature_valid(signer, public_key_pem):
    data = b"some data to sign"
    signature = signer(data)
    signature_b64 = base64.b64encode(signature).decode('utf-8')
    
    assert verify_signature(data, signature_b64, public_key_pem) == (True, None)

def test_verify_signature_invalid_signature(public_key_pem):
    data = b"some data"
    # Random bytes as signature
    bad_signature = base64.b64encode(b"0"*64).decode('utf-8')
    assert verify_signature(data, bad_signature, public_key_pem)[0] is False

def test_verify_signature_invalid_key_format():
    data = b"data"
    sig = base64.b64encode(b"sig").decode('utf-8')
    bad_key = "-----BEGIN PUBLIC KEY-----\nInvalidKey\n-----END PUBLIC KEY-----"
    
    assert verify_signature(data, sig, bad_key)[0] is False

def test_verify_signature_unsupported_key_type():
    # DSA Key (not supported yet)
    dsa_key = dsa.generate_private_key(key_size=2048)
    dsa_pub = dsa_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')
    
    data = b"data"
    sig = base64.b64encode(b"sig").decode('utf-8')
    
    valid, err = verify_signature(data, sig, dsa_pub)
    assert not valid
    assert "unsupported key type" in err

def test_rsa_verification():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_key = private_key.public_key()
    
    pem_public = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    
    payload = b"test payload"
    signature = private_key.sign(
        payload,
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    sig_b64 = base64.b64encode(signature).decode()
    
    valid, err = verify_signature(payload, sig_b64, pem_public)
    assert valid, f"RSA verification failed: {err}"
    
    # Test invalid signature
    valid, err = verify_signature(payload, base64.b64encode(b"bad").decode(), pem_public)
    assert not valid

def test_ecdsa_verification():
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()
    
    pem_public = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()
    
    payload = b"test payload"
    signature = private_key.sign(
        payload,
        ec.ECDSA(hashes.SHA256())
    )
    sig_b64 = base64.b64encode(signature).decode()
    
    valid, err = verify_signature(payload, sig_b64, pem_public)
    assert valid, f"ECDSA verification failed: {err}"