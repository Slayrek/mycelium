import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

@dataclass
class EthernetConfig:
    enabled: bool = True
    interfaces: List[str] = field(default_factory=list) # Empty means all active interfaces
    ether_type: int = 0x88B5 # Default 88B5 for local experimental

@dataclass
class RadioConfig:
    enabled: bool = False
    interface: str = ""

@dataclass
class MyceliumConfig:
    node_name: str
    relay: bool = True
    encryption: bool = True
    mtu: int = 1500
    ethernet: EthernetConfig = field(default_factory=EthernetConfig)
    radio: RadioConfig = field(default_factory=RadioConfig)

def load_config(config_path: str | Path) -> MyceliumConfig:
    """
    Loads configuration from a TOML file.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
        
    with open(path, "rb") as f:
        data = tomllib.load(f)
        
    eth_data = data.get("ethernet", {})
    radio_data = data.get("radio", {})
    
    eth_config = EthernetConfig(
        enabled=eth_data.get("enabled", True),
        interfaces=eth_data.get("interfaces", []),
        ether_type=eth_data.get("ether_type", 0x88B5)
    )
    
    radio_config = RadioConfig(
        enabled=radio_data.get("enabled", False),
        interface=radio_data.get("interface", "")
    )
    
    return MyceliumConfig(
        node_name=data.get("node_name", "unknown_node"),
        relay=data.get("relay", True),
        encryption=data.get("encryption", True),
        mtu=data.get("mtu", 1500),
        ethernet=eth_config,
        radio=radio_config
    )
