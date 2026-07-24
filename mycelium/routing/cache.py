import time
from collections import OrderedDict

class PacketCache:
    """
    LRU Cache to remember recently seen packets (by SourceID + PacketID).
    Essential for preventing broadcast storms and routing loops in a mesh.
    """
    def __init__(self, max_size: int = 10000, ttl_seconds: float = 60.0):
        self.cache = OrderedDict()
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds

    def is_seen_and_mark(self, source_id: bytes, packet_id: int) -> bool:
        """
        Returns True if the packet was already seen.
        Otherwise records it and returns False.
        """
        key = (source_id, packet_id)
        now = time.time()
        
        if key in self.cache:
            # Move to end to indicate recent access
            self.cache.move_to_end(key)
            return True
            
        self.cache[key] = now
        
        if len(self.cache) > self.max_size:
            self.cache.popitem(last=False) # Remove oldest
            
        return False

    def cleanup(self) -> None:
        """Removes expired entries from the cache."""
        now = time.time()
        keys_to_delete = []
        for key, timestamp in self.cache.items():
            if now - timestamp > self.ttl_seconds:
                keys_to_delete.append(key)
            else:
                # OrderedDict preserves insertion order, so we can break early
                break
                
        for k in keys_to_delete:
            del self.cache[k]
