<div align="center">
  <img src="docs/favicon.png" alt="Mycelium Logo" width="128">
  <h1>Mycelium</h1>
  <p><b>Zero Infrastructure Mesh Network</b></p>
  
  [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
  [![Windows](https://img.shields.io/badge/OS-Windows-blue)]()
  [![Protocol](https://img.shields.io/badge/Layer-L2%20Ethernet-green)]()
</div>

## 🌐 What is Mycelium?
Mycelium is a decentralized, peer-to-peer mesh networking protocol that operates entirely on **Raw Ethernet** (Layer 2). It bypasses the traditional internet infrastructure—no IPs, no DNS, no NAT, no servers, and no ISPs. 

If you have a physical connection (Ethernet cable, Wi-Fi Direct, Radmin VPN, or future LoRa modules), Mycelium will discover peers, build a decentralized routing table, and securely forward your messages across the network.

**[Visit the Website](https://Slayrek.github.io/mycelium/)**

## ✨ Key Features
- **Zero Configuration:** Just select your network interface and start sending. Nodes discover each other automatically via L2 broadcast beacons.
- **Pure Layer 2:** Uses a custom EtherType (`0x88B5`) to route packets below the IP layer. Invisible to traditional firewalls.
- **End-to-End Encryption:** Your Node ID is your public key. Every payload is symmetrically encrypted with military-grade **XSalsa20-Poly1305** after an automatic X25519 ECDH key exchange.
- **Multi-Hop Routing:** Messages leap from node to node to reach their destination. Built for resilience and ad-hoc communication.
- **Offline First:** Designed for apocalyptic or off-grid scenarios. Works flawlessly without the internet.

## 🚀 Quick Start (Windows)

### Download
1. Download the latest `MyceliumInstaller.exe` from the [Releases](https://github.com/Slayrek/mycelium/releases) tab.
2. Run the installer. It will install the Mycelium CLI and optionally the required **Npcap** driver.

### Usage
Open PowerShell or CMD:

```powershell
# Start the background daemon
mycelium start

# Check network status (in another terminal)
mycelium status

# List discovered neighbors
mycelium nodes

# Send an encrypted message to a Node ID
mycelium send <DEST_NODE_ID> "Hello from the decentralized web!"
```

## 🛠️ Building from Source
Requires Python 3.11+ and Npcap.

```bash
git clone https://github.com/Slayrek/mycelium.git
cd mycelium
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python mycelium.py start
```

## 🍄 Architecture
Mycelium uses a **Flat Header + E2E Payload** routing model. 
- **Packet Structure:** 77-byte unencrypted header (Magic, Version, Type, TTL, Flags, Source ID, Dest ID, Monotonic Packet ID) + Encrypted Payload.
- **Loop Prevention:** Every node maintains an LRU `PacketCache` to instantly drop cyclic packets, backed by a strict hop-count TTL.
- **Discovery:** Nodes broadcast signed Beacon packets (using Ed25519) on a Trickle-inspired randomized interval to announce their presence.

## 📜 License
MIT License.
