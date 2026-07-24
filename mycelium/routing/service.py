import asyncio
import logging
from mycelium.protocol import Packet, PacketType, PacketFlags
from mycelium.crypto import Identity, verify_signature
from mycelium.routing.tables import RoutingTable
from mycelium.routing.cache import PacketCache
from mycelium.transport.base import Transport

logger = logging.getLogger(__name__)

class RoutingService:
    """
    Orchestrates packet processing:
    - Reads from Transport
    - Checks duplicate cache
    - Processes Beacons
    - Forwards data packets
    """
    def __init__(self, identity: Identity, transport: Transport, routing_table: RoutingTable):
        self.identity = identity
        self.transport = transport
        self.routing_table = routing_table
        self.cache = PacketCache()
        self.app_queue = asyncio.Queue()
        self.running = False
        self.task = None

    async def start(self) -> None:
        self.running = True
        self.task = asyncio.create_task(self._receive_loop())

    async def stop(self) -> None:
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass

    async def _receive_loop(self) -> None:
        while self.running:
            try:
                raw_data = await self.transport.receive()
                packet = Packet.decode(raw_data)
                await self.process_packet(packet)
            except asyncio.CancelledError:
                break
            except Exception as e:
                # Use TRACE or DEBUG for corrupted packets to avoid log spam
                logger.debug(f"Packet process error: {e}")

    async def process_packet(self, packet: Packet) -> None:
        # 1. Ignore our own packets (we might hear our own broadcast)
        if packet.source_id == self.identity.node_id:
            return
            
        # 2. Duplicate suppression (Loop prevention)
        if self.cache.is_seen_and_mark(packet.source_id, packet.packet_id):
            return
            
        # 3. Process Discovery Beacons
        if packet.packet_type == PacketType.DISCOVERY:
            self._handle_discovery(packet)
            return

        # 4. Routing logic
        is_broadcast = (packet.flags & PacketFlags.BROADCAST) != 0
        is_for_me = packet.dest_id == self.identity.node_id
        
        # Deliver to application layer if it's meant for us
        if is_for_me or is_broadcast:
            await self.app_queue.put(packet)
            
        # 5. Forwarding logic (BATMAN-like)
        # If it's not exclusively for me, and TTL permits, forward it
        if not is_for_me and packet.ttl > 1:
            packet.ttl -= 1
            # In a full mesh, if we are forwarding, we broadcast it on L2.
            # Our EthernetTransport transmits it to all neighbors physically.
            # Neighbors will check their caches and TTL.
            await self.transport.send(packet.encode())

    def _handle_discovery(self, packet: Packet) -> None:
        """
        Validates discovery packet and updates neighbor table.
        """
        if len(packet.payload) < 72: # 64 bytes sig + 8 bytes timestamp
            return
            
        signature = packet.payload[:64]
        timestamp = packet.payload[64:72]
        
        if verify_signature(packet.source_id, signature, timestamp):
            self.routing_table.update_neighbor(packet.source_id)
            logger.debug(f"Discovered neighbor: {packet.source_id.hex()[:8]}")
