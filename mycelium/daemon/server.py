import asyncio
import json
import logging
from mycelium.api.network import Network

logger = logging.getLogger(__name__)

class DaemonServer:
    """
    Local TCP IPC Server for communicating with the CLI.
    Allows CLI tools to query status and send messages via the running daemon.
    """
    def __init__(self, network: Network, host: str = "127.0.0.1", port: int = 9876):
        self.network = network
        self.host = host
        self.port = port
        self.server = None

    async def handle_client(self, reader, writer):
        try:
            data = await reader.readline()
            if not data:
                return
            
            req = json.loads(data.decode().strip())
            cmd = req.get("cmd")
            response = {"status": "error", "msg": "Unknown command"}
            
            if cmd == "status":
                response = {
                    "status": "ok",
                    "node_id": self.network.identity.node_id.hex(),
                    "neighbors_count": len(self.network.routing_table.neighbors)
                }
            elif cmd == "nodes":
                neighbors = [n.hex() for n in self.network.routing_table.neighbors.keys()]
                response = {"status": "ok", "nodes": neighbors}
            elif cmd == "send":
                dest = bytes.fromhex(req.get("dest"))
                msg = req.get("msg").encode()
                await self.network.send(dest, msg)
                response = {"status": "ok", "msg": "Message queued for sending"}
            elif cmd == "stop":
                response = {"status": "ok", "msg": "Stopping daemon..."}
                asyncio.create_task(self.stop_daemon())
                
            writer.write((json.dumps(response) + "\n").encode())
            await writer.drain()
        except Exception as e:
            logger.error(f"IPC Error: {e}")
        finally:
            writer.close()
            await writer.wait_closed()

    async def start(self):
        self.server = await asyncio.start_server(self.handle_client, self.host, self.port)
        logger.info(f"Daemon API listening on {self.host}:{self.port}")

    async def stop(self):
        if self.server:
            self.server.close()
            await self.server.wait_closed()

    async def stop_daemon(self):
        # Give a short delay to allow the response to be sent to the CLI
        await asyncio.sleep(0.2)
        import sys
        sys.exit(0)
