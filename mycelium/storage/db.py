import sqlite3
import time
from pathlib import Path
from typing import List

class Storage:
    def __init__(self, db_path: str = "mycelium.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS known_nodes (
                    node_id TEXT PRIMARY KEY,
                    last_seen REAL
                )
            ''')
            conn.execute('''
                CREATE TABLE IF NOT EXISTS shared_keys (
                    node_id TEXT PRIMARY KEY,
                    key_data BLOB
                )
            ''')

    def save_node(self, node_id: bytes, last_seen: float = None):
        if last_seen is None:
            last_seen = time.time()
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO known_nodes (node_id, last_seen)
                VALUES (?, ?)
            ''', (node_id.hex(), last_seen))

    def get_known_nodes(self) -> List[bytes]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT node_id FROM known_nodes')
            return [bytes.fromhex(row[0]) for row in cursor.fetchall()]

    def save_shared_key(self, node_id: bytes, shared_key: bytes):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                INSERT OR REPLACE INTO shared_keys (node_id, key_data)
                VALUES (?, ?)
            ''', (node_id.hex(), shared_key))

    def load_shared_keys(self) -> dict:
        keys = {}
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('SELECT node_id, key_data FROM shared_keys')
            for row in cursor.fetchall():
                keys[bytes.fromhex(row[0])] = row[1]
        return keys
