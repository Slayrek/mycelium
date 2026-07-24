from mycelium.crypto import Identity, verify_signature, get_shared_key, encrypt_payload, decrypt_payload
from mycelium.protocol import Packet, PacketType, PacketFlags
import os

def test_crypto():
    id1 = Identity.generate()
    id2 = Identity.generate()
    
    # Signature test
    msg = b"hello mesh"
    sig = id1.sign(msg)
    assert verify_signature(id1.node_id, sig, msg) == True
    assert verify_signature(id2.node_id, sig, msg) == False
    
    # ECDH + Encryption test
    shared1 = get_shared_key(id1.signing_key, id2.node_id)
    shared2 = get_shared_key(id2.signing_key, id1.node_id)
    assert shared1 == shared2
    
    plaintext = b"secret message"
    ciphertext = encrypt_payload(shared1, plaintext)
    decrypted = decrypt_payload(shared2, ciphertext)
    assert decrypted == plaintext
    print("Crypto OK")

def test_protocol():
    id1 = Identity.generate()
    id2 = Identity.generate()
    
    pkt = Packet(
        packet_type=PacketType.DATA,
        ttl=16,
        flags=PacketFlags.ENCRYPTED,
        source_id=id1.node_id,
        dest_id=id2.node_id,
        packet_id=12345,
        payload=b"test payload 123"
    )
    
    encoded = pkt.encode()
    decoded = Packet.decode(encoded)
    
    assert decoded.packet_type == PacketType.DATA
    assert decoded.ttl == 16
    assert decoded.flags == PacketFlags.ENCRYPTED
    assert decoded.source_id == id1.node_id
    assert decoded.dest_id == id2.node_id
    assert decoded.packet_id == 12345
    assert decoded.payload == b"test payload 123"
    print("Protocol OK")

if __name__ == "__main__":
    test_crypto()
    test_protocol()
