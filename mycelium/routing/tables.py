import time
from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class Neighbor:
    node_id: bytes
    last_seen: float
    
@dataclass
class Route:
    destination_id: bytes
    next_hop_id: bytes
    hop_count: int
    last_updated: float

class RoutingTable:
    def __init__(self):
        # destination_id -> Route
        self.routes: Dict[bytes, Route] = {}
        # neighbor_id -> Neighbor
        self.neighbors: Dict[bytes, Neighbor] = {}

    def update_neighbor(self, node_id: bytes) -> None:
        """Records that a neighbor is directly reachable."""
        self.neighbors[node_id] = Neighbor(node_id=node_id, last_seen=time.time())
        # A direct neighbor is a route to itself with hop_count=1
        self.update_route(node_id, next_hop_id=node_id, hop_count=1)

    def update_route(self, destination_id: bytes, next_hop_id: bytes, hop_count: int) -> bool:
        """
        Updates the routing table.
        Returns True if the route was new or improved.
        """
        now = time.time()
        
        if destination_id not in self.routes:
            self.routes[destination_id] = Route(destination_id, next_hop_id, hop_count, now)
            return True
            
        existing = self.routes[destination_id]
        # Update if it's a shorter path, or it's an update from the existing next_hop
        if hop_count < existing.hop_count or existing.next_hop_id == next_hop_id:
            existing.next_hop_id = next_hop_id
            existing.hop_count = hop_count
            existing.last_updated = now
            return True
            
        return False

    def get_next_hop(self, destination_id: bytes) -> Optional[bytes]:
        route = self.routes.get(destination_id)
        if route:
            return route.next_hop_id
        return None

    def cleanup_stale(self, timeout: float = 300.0) -> None:
        """Removes neighbors and routes that haven't been updated recently."""
        now = time.time()
        
        stale_neighbors = [n for n, v in self.neighbors.items() if (now - v.last_seen) > timeout]
        for n in stale_neighbors:
            del self.neighbors[n]
            
        stale_routes = [
            dest for dest, r in self.routes.items() 
            if r.next_hop_id in stale_neighbors or (now - r.last_updated) > timeout * 2
        ]
        for dest in stale_routes:
            del self.routes[dest]
