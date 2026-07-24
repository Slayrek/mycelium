from abc import ABC, abstractmethod

class Transport(ABC):
    @abstractmethod
    async def send(self, data: bytes) -> None:
        """Sends raw bytes over the transport."""
        pass

    @abstractmethod
    async def receive(self) -> bytes:
        """Receives raw bytes from the transport."""
        pass

    @abstractmethod
    async def start(self) -> None:
        """Starts the transport (e.g. binding sockets, starting sniffers)."""
        pass

    @abstractmethod
    async def stop(self) -> None:
        """Stops the transport."""
        pass
