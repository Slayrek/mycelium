import nacl.signing
import nacl.exceptions
from pathlib import Path

class Identity:
    def __init__(self, signing_key: nacl.signing.SigningKey):
        self.signing_key = signing_key
        self.verify_key = signing_key.verify_key
        # Node ID is the raw 32 bytes of the Ed25519 public key
        self.node_id = self.verify_key.encode()

    @classmethod
    def generate(cls) -> 'Identity':
        return cls(nacl.signing.SigningKey.generate())

    @classmethod
    def load_or_generate(cls, path: str | Path) -> 'Identity':
        """
        Loads an identity from a file, or generates a new one if the file doesn't exist.
        """
        path = Path(path)
        if path.exists():
            with open(path, "rb") as f:
                seed = f.read()
                return cls(nacl.signing.SigningKey(seed))
        else:
            identity = cls.generate()
            identity.save(path)
            return identity

    def save(self, path: str | Path) -> None:
        """
        Saves the raw private key seed to a file.
        """
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "wb") as f:
            f.write(self.signing_key.encode())

    def sign(self, data: bytes) -> bytes:
        """
        Signs the data using the Ed25519 private key.
        Returns a 64-byte signature.
        """
        return self.signing_key.sign(data).signature

def verify_signature(public_key_bytes: bytes, signature: bytes, data: bytes) -> bool:
    """
    Verifies an Ed25519 signature given the raw public key bytes.
    """
    try:
        verify_key = nacl.signing.VerifyKey(public_key_bytes)
        verify_key.verify(data, signature)
        return True
    except nacl.exceptions.BadSignatureError:
        return False
    except Exception:
        # Catch other errors, e.g., wrong key size
        return False
