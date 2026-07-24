import argparse
import asyncio
import json
import socket
import sys

def send_ipc(cmd, **kwargs):
    req = {"cmd": cmd}
    req.update(kwargs)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("127.0.0.1", 9876))
        s.sendall((json.dumps(req) + "\n").encode())
        resp = s.makefile().readline()
        print(json.dumps(json.loads(resp), indent=2))
        s.close()
    except ConnectionRefusedError:
        print("Error: Mycelium Daemon is not running.")

def cmd_start():
    print("Starting Mycelium daemon...")
    import sys
    from mycelium.crypto.identity import Identity
    from mycelium.api.network import Network
    from mycelium.transport.ethernet import EthernetTransport
    from mycelium.daemon.server import DaemonServer
    from mycelium.utils.logger import setup_logger
    from scapy.all import get_working_ifaces, conf
    import traceback
    
    setup_logger("mycelium")
    identity = Identity.load_or_generate("identity.key")
    
    # Кращий вибір інтерфейсу
    interfaces = get_working_ifaces()
    valid_ifaces = [i for i in interfaces if "Loopback" not in i.name and getattr(i, 'mac', '') not in ('', '00:00:00:00:00:00') and 'Miniport' not in i.name]
    
    if not valid_ifaces:
        print("No active network interfaces found.")
        sys.exit(1)
        
    if len(valid_ifaces) == 1:
        selected_iface = valid_ifaces[0]
    else:
        print("\nAvailable interfaces:")
        for idx, iface in enumerate(valid_ifaces):
            print(f"[{idx}] {iface.name} ({iface.description}) MAC: {iface.mac}")
        
        try:
            choice = int(input("\nSelect interface number: "))
            selected_iface = valid_ifaces[choice]
        except (ValueError, IndexError):
            print("Invalid choice, defaulting to 0")
            selected_iface = valid_ifaces[0]
            
    print(f"\nUsing interface: {selected_iface.name} ({selected_iface.description})")
    
    transport = EthernetTransport(interface=selected_iface.network_name) # Npcap UUID
    net = Network(identity, transport)
    
    async def run_daemon():
        await net.start()
        server = DaemonServer(net)
        await server.start()
        
        print(f"\n[DAEMON RUNNING]")
        print(f"Node ID: {identity.node_id.hex()}")
        print("Waiting for packets...\n")
        
        try:
            while True:
                sender, msg = await net.receive()
                print(f"[RECV] from {sender.hex()[:8]}: {msg.decode(errors='ignore')}")
        except asyncio.CancelledError:
            pass
        except BaseException as e:
            print(f"\n[FATAL ERROR] {type(e).__name__}: {e}")
            traceback.print_exc()
        finally:
            await server.stop()
            await net.stop()
            
    try:
        asyncio.run(run_daemon())
    except KeyboardInterrupt:
        print("\nDaemon stopped by user.")

def main():
    parser = argparse.ArgumentParser(prog="mycelium", description="Mycelium Mesh Network CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    subparsers.add_parser("start", help="Start the background daemon")
    subparsers.add_parser("stop", help="Stop the background daemon")
    subparsers.add_parser("status", help="Get daemon status")
    subparsers.add_parser("nodes", help="List discovered nodes")
    
    send_parser = subparsers.add_parser("send", help="Send message to a node")
    send_parser.add_argument("dest", help="Destination Node ID (hex)")
    send_parser.add_argument("msg", help="Message text")
    
    args = parser.parse_args()
    
    if args.command == "start":
        cmd_start()
    elif args.command == "stop":
        send_ipc("stop")
    elif args.command == "status":
        send_ipc("status")
    elif args.command == "nodes":
        send_ipc("nodes")
    elif args.command == "send":
        send_ipc("send", dest=args.dest, msg=args.msg)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
