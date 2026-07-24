import nacl.public
import nacl.signing
import nacl.secret
import nacl.utils

def get_shared_key(signing_key: nacl.signing.SigningKey, peer_public_key_bytes: bytes) -> bytes:
    """
    Converts Ed25519 keys to X25519 and computes a shared secret (ECDH).
    This shared secret is used for XSalsa20-Poly1305 encryption.
    """
    private_key_x = signing_key.to_curve25519_private_key()
    
    peer_verify_key = nacl.signing.VerifyKey(peer_public_key_bytes)
    peer_public_key_x = peer_verify_key.to_curve25519_public_key()
    
    box = nacl.public.Box(private_key_x, peer_public_key_x)
    return box.shared_key()

def encrypt_payload(shared_key: bytes, plaintext: bytes) -> bytes:
    """
    Encrypts a payload using XSalsa20-Poly1305.
    Returns: nonce (24 bytes) + ciphertext (includes a 16-byte MAC).
    """
    box = nacl.secret.SecretBox(shared_key)
    nonce = nacl.utils.random(nacl.secret.SecretBox.NONCE_SIZE)
    encrypted = box.encrypt(plaintext, nonce)
    return bytes(encrypted)

def decrypt_payload(shared_key: bytes, encrypted_data: bytes) -> bytes:
    """
    Decrypts a payload using XSalsa20-Poly1305.
    encrypted_data should be: nonce (24 bytes) + ciphertext (includes MAC).
    """
    box = nacl.secret.SecretBox(shared_key)
    return box.decrypt(encrypted_data)
