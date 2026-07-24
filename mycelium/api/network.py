import asyncio
import logging
import random
import time
from mycelium.protocol import Packet, PacketType, PacketFlags
from mycelium.crypto import Identity, encrypt_payload, decrypt_payload, get_shared_key
from mycelium.transport.base import Transport
from mycelium.routing.service import RoutingService
from mycelium.routing.tables import RoutingTable
from mycelium.discovery.service import DiscoveryService
from mycelium.storage.db import Storage

logger = logging.getLogger(__name__)

class Network:
    """
    Main API for Mycelium.
    Orchestrates identity, transport, routing, and discovery.
    """
    def __init__(self, identity: Identity, transport: Transport):
        self.identity = identity
        self.transport = transport
        self.routing_table = RoutingTable()
        self.storage = Storage()
        
        self.routing_service = RoutingService(self.identity, self.transport, self.routing_table)
        self.discovery_service = DiscoveryService(self.identity, self.transport, self.routing_table)
        
        self.packet_counter = int(time.time()) & 0xFFFFFF  # Запобігання колізіям при рестарті демона
        
        # Load persisted data
        self.shared_keys = self.storage.load_shared_keys()
        for node in self.storage.get_known_nodes():
            if node != self.identity.node_id:
                # Add historical nodes to routing table with max hops
                self.routing_table.update_route(node, b'\x00'*32, 255)

    async def start(self):
        await self.transport.start()
        await self.routing_service.start()
        await self.discovery_service.start()
        logger.info(f"Node Started. ID: {self.identity.node_id.hex()[:16]}...")

    async def stop(self):
        await self.discovery_service.stop()
        await self.routing_service.stop()
        await self.transport.stop()
        logger.info("Node Stopped.")

    async def send(self, dest_id: bytes, data: bytes):
        """
        Sends an encrypted data payload to dest_id.
        """
        if dest_id not in self.shared_keys:
            self.shared_keys[dest_id] = get_shared_key(self.identity.signing_key, dest_id)
            self.storage.save_shared_key(dest_id, self.shared_keys[dest_id])
            
        shared_key = self.shared_keys[dest_id]
        encrypted_data = encrypt_payload(shared_key, data)
        
        self.packet_counter = (self.packet_counter + 1) & 0xFFFFFFFF
        packet = Packet(
            packet_type=PacketType.DATA,
            ttl=32, # Default max hops
            flags=PacketFlags.ENCRYPTED.value,
            source_id=self.identity.node_id,
            dest_id=dest_id,
            packet_id=self.packet_counter,
            payload=encrypted_data
        )
        
        self.storage.save_node(dest_id)
        await self.transport.send(packet.encode())

    async def receive(self) -> tuple[bytes, bytes]:
        """
        Wait for and return the next data message.
        Returns: (source_id, plaintext)
        """
        while True:
            packet = await self.routing_service.app_queue.get()
            
            if packet.packet_type == PacketType.DATA:
                self.storage.save_node(packet.source_id)
                
                if packet.flags & PacketFlags.ENCRYPTED:
                    if packet.source_id not in self.shared_keys:
                        self.shared_keys[packet.source_id] = get_shared_key(
                            self.identity.signing_key, packet.source_id
                        )
                        self.storage.save_shared_key(packet.source_id, self.shared_keys[packet.source_id])
                        
                    shared_key = self.shared_keys[packet.source_id]
                    try:
                        plaintext = decrypt_payload(shared_key, packet.payload)
                        return (packet.source_id, plaintext)
                    except Exception as e:
                        logger.error(f"Decryption failed: {e}")
                else:
                    return (packet.source_id, packet.payload)
