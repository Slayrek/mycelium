import asyncio
from .base import Transport

class LoopbackTransport(Transport):
    """
    A simple in-memory transport for testing without physical network interfaces.
    """
    def __init__(self):
        self.queue = asyncio.Queue()
        self.running = False

    async def start(self) -> None:
        self.running = True

    async def stop(self) -> None:
        self.running = False

    async def send(self, data: bytes) -> None:
        if self.running:
            await self.queue.put(data)

    async def receive(self) -> bytes:
        if not self.running:
            raise RuntimeError("Transport is not running")
        return await self.queue.get()
