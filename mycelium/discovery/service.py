import asyncio
import logging
import struct
import random
import time
from mycelium.protocol import Packet, PacketType, PacketFlags
from mycelium.crypto import Identity
from mycelium.routing.tables import RoutingTable
from mycelium.transport.base import Transport

logger = logging.getLogger(__name__)

class DiscoveryService:
    """
    Broadcasts beacons periodically so neighbors can discover us.
    """
    def __init__(self, identity: Identity, transport: Transport, routing_table: RoutingTable, interval: float = 5.0):
        self.identity = identity
        self.transport = transport
        self.routing_table = routing_table
        self.interval = interval
        self.running = False
        self.task = None
        self.beacon_counter = 0

    async def start(self) -> None:
        self.running = True
        self.task = asyncio.create_task(self._beacon_loop())

    async def stop(self) -> None:
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def _beacon_loop(self) -> None:
        while self.running:
            try:
                await self.send_beacon()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error sending beacon: {e}", exc_info=True)
                
            # Add jitter (e.g. ±10%) to prevent synchronization storms
            jitter = random.uniform(-self.interval * 0.1, self.interval * 0.1)
            await asyncio.sleep(self.interval + jitter)

    async def send_beacon(self) -> None:
        """
        Creates a discovery packet. Payload is a signed timestamp.
        """
        timestamp_bytes = struct.pack("!d", time.time())
        signature = self.identity.sign(timestamp_bytes)
        payload = signature + timestamp_bytes
        
        self.beacon_counter = (self.beacon_counter + 1) & 0xFFFFFFFF
        packet = Packet(
            packet_type=PacketType.DISCOVERY,
            ttl=1,  # Beacons never forwarded by intermediate nodes
            flags=PacketFlags.BROADCAST.value,
            source_id=self.identity.node_id,
            dest_id=b'\x00' * 32,
            packet_id=self.beacon_counter,
            payload=payload
        )
        
        await self.transport.send(packet.encode())
