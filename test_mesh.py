import asyncio
import logging
from mycelium.crypto.identity import Identity
from mycelium.transport.virtual import VirtualSwitch, VirtualTransport
from mycelium.api.network import Network
from mycelium.utils.logger import setup_logger

async def main():
    setup_logger("mycelium", console_level=logging.WARNING) # Only warnings/errors to console for clean output
    print("Initializing Virtual Mesh Switch...")
    switch = VirtualSwitch()
    
    print("Starting Node A...")
    id_a = Identity.generate()
    net_a = Network(id_a, VirtualTransport(switch))
    await net_a.start()
    
    print("Starting Node B...")
    id_b = Identity.generate()
    net_b = Network(id_b, VirtualTransport(switch))
    await net_b.start()
    
    print("\nWaiting 6 seconds for Discovery Beacons to propagate...")
    await asyncio.sleep(6.0)
    
    neighbors_a = [n.hex()[:8] for n in net_a.routing_table.neighbors.keys()]
    neighbors_b = [n.hex()[:8] for n in net_b.routing_table.neighbors.keys()]
    
    print(f"Node A Neighbors: {neighbors_a}")
    print(f"Node B Neighbors: {neighbors_b}")
    
    print("\nSending encrypted message from Node A to Node B...")
    msg = b"Hello from Node A! This payload is encrypted with XSalsa20-Poly1305!"
    await net_a.send(id_b.node_id, msg)
    
    try:
        sender, received = await asyncio.wait_for(net_b.receive(), timeout=2.0)
        print(f"\n[Node B Received] from {sender.hex()[:8]}:")
        print(f"--> {received.decode()}")
    except asyncio.TimeoutError:
        print("\n[Node B] Timeout waiting for message!")

    await net_a.stop()
    await net_b.stop()

if __name__ == "__main__":
    asyncio.run(main())
