import struct
from dataclasses import dataclass
from .types import PacketType

MAGIC = b"MYCE"
VERSION = 1

# Format: Magic (4s), Version (B), Type (B), TTL (B), Flags (B), SourceID (32s), DestID (32s), PacketID (I), PayloadLength (H)
HEADER_FORMAT = "!4sBBBB32s32sIH"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)

@dataclass
class Packet:
    packet_type: PacketType
    ttl: int
    flags: int
    source_id: bytes
    dest_id: bytes
    packet_id: int
    payload: bytes
    
    def encode(self) -> bytes:
        """
        Encodes the packet into raw bytes for transmission.
        """
        payload_len = len(self.payload)
        header = struct.pack(
            HEADER_FORMAT,
            MAGIC,
            VERSION,
            self.packet_type.value,
            self.ttl,
            self.flags,
            self.source_id,
            self.dest_id,
            self.packet_id,
            payload_len
        )
        return header + self.payload

    @classmethod
    def decode(cls, data: bytes) -> 'Packet':
        """
        Decodes raw bytes into a Packet object.
        """
        if len(data) < HEADER_SIZE:
            raise ValueError(f"Packet too short: {len(data)} bytes")
            
        magic, version, ptype, ttl, flags, src, dst, pid, plen = struct.unpack(
            HEADER_FORMAT, data[:HEADER_SIZE]
        )
        
        if magic != MAGIC:
            raise ValueError(f"Invalid magic: {magic!r}")
            
        if version != VERSION:
            raise ValueError(f"Unsupported version: {version}")
            
        if len(data) < HEADER_SIZE + plen:
            raise ValueError(f"Payload length mismatch. Expected {plen}, got {len(data) - HEADER_SIZE}")
            
        payload = data[HEADER_SIZE:HEADER_SIZE+plen]
        
        return cls(
            packet_type=PacketType(ptype),
            ttl=ttl,
            flags=flags,
            source_id=src,
            dest_id=dst,
            packet_id=pid,
            payload=payload
        )
