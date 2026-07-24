import asyncio
from mycelium.transport.base import Transport

class VirtualSwitch:
    """A simulated L2 Switch to test multiple virtual transports in memory."""
    def __init__(self):
        self.ports = []
        
    def register(self, transport):
        self.ports.append(transport)
        
    def broadcast(self, data: bytes, sender):
        for port in self.ports:
            if port != sender and port.running:
                port.queue.put_nowait(data)

class VirtualTransport(Transport):
    """A transport that connects to a VirtualSwitch."""
    def __init__(self, switch: VirtualSwitch):
        self.switch = switch
        self.queue = asyncio.Queue()
        self.running = False
        
    async def start(self) -> None:
        self.running = True
        self.switch.register(self)
        
    async def stop(self) -> None:
        self.running = False
        
    async def send(self, data: bytes) -> None:
        if self.running:
            self.switch.broadcast(data, self)
            
    async def receive(self) -> bytes:
        return await self.queue.get()
