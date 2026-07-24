import asyncio
import logging
from scapy.all import sendp, AsyncSniffer
from scapy.layers.l2 import Ether
from .base import Transport

logger = logging.getLogger(__name__)

class EthernetTransport(Transport):
    """
    Transport layer that sends and receives raw Ethernet frames using Scapy (Npcap on Windows).
    """
    def __init__(self, interface: str, ether_type: int = 0x88B5):
        self.interface = interface
        self.ether_type = ether_type
        self.queue = asyncio.Queue()
        self.sniffer = None
        self.running = False
        self.loop = None

    def _packet_handler(self, packet):
        # When a packet is captured by Scapy's sniffer thread, it's passed here.
        # We need to extract the raw payload and put it in our asyncio queue.
        if self.running and self.loop and packet.haslayer(Ether):
            payload = bytes(packet[Ether].payload)
            self.loop.call_soon_threadsafe(self.queue.put_nowait, payload)

    async def start(self) -> None:
        self.running = True
        self.loop = asyncio.get_running_loop()
        
        # BPF filter: only capture our specific EtherType to ignore unrelated traffic
        bpf_filter = f"ether proto 0x{self.ether_type:04x}"
        
        logger.info(f"Starting EthernetTransport on {self.interface} (EtherType 0x{self.ether_type:04X})")
        
        # AsyncSniffer runs in a background thread
        self.sniffer = AsyncSniffer(
            iface=self.interface,
            filter=bpf_filter,
            prn=self._packet_handler,
            store=False
        )
        self.sniffer.start()

    async def stop(self) -> None:
        logger.info(f"Stopping EthernetTransport on {self.interface}")
        self.running = False
        if self.sniffer:
            self.sniffer.stop()

    async def send(self, data: bytes) -> None:
        if not self.running:
            return
            
        # L2 Broadcast MAC Address. We rely on Mesh Routing to handle logical routing.
        frame = Ether(dst="ff:ff:ff:ff:ff:ff", type=self.ether_type) / data
        
        # sendp blocks, so execute in a thread pool
        await self.loop.run_in_executor(None, lambda: sendp(frame, iface=self.interface, verbose=False))

    async def receive(self) -> bytes:
        return await self.queue.get()
