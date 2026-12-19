import time
import hashlib
import json

from collections import OrderedDict
from threading import Lock
from copy import deepcopy


class AICache:

    def __init__(self, max_size=100, ttl=3600):

        # Maximum number of cached responses
        self.max_size = max_size

        # Cache expiration time in seconds
        self.ttl = ttl

        # Maintain access order for LRU eviction
        self.cache = OrderedDict()

        # Protect cache during concurrent requests
        self.lock = Lock()

    def generate_key(self, prompt, model):

        # Combine prompt and model identity
        data = json.dumps(
            {
                "prompt": prompt,
                "model": model,
                "version": "1"
            },
            sort_keys=True
        )

        # Generate a unique SHA-256 fingerprint
        return hashlib.sha256(
            data.encode("utf-8")
        ).hexdigest()

    def get(self, key):

        with self.lock:

            # Cache miss
            if key not in self.cache:
                return None

            entry = self.cache[key]

            # Remove expired entries
            if time.monotonic() >= entry["expires_at"]:

                del self.cache[key]

                return None

            # Mark as recently accessed
            self.cache.move_to_end(key)

            # Prevent modification of cached data
            return deepcopy(entry["value"])

    def set(self, key, value):

        with self.lock:

            # Store response with expiration time
            self.cache[key] = {
                "value": deepcopy(value),
                "expires_at": time.monotonic() + self.ttl
            }

            self.cache.move_to_end(key)

            # Remove least recently used entries
            while len(self.cache) > self.max_size:

                self.cache.popitem(last=False)

    def clear(self):

        with self.lock:
            self.cache.clear()


# Shared cache across AIExplainer instances
ai_cache = AICache()