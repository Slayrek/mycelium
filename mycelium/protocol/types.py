from enum import IntEnum

class PacketType(IntEnum):
    HEARTBEAT = 1
    DISCOVERY = 2
    DATA = 3
    ACK = 4
    ROUTE_REQUEST = 5
    ROUTE_REPLY = 6
    ROUTE_UPDATE = 7
    PING = 8
    PONG = 9
    BROADCAST = 10
    DISCONNECT = 11

class PacketFlags(IntEnum):
    NONE = 0
    ENCRYPTED = 1 << 0
    ACK_REQUIRED = 1 << 1
    BROADCAST = 1 << 2
