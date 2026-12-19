import unittest
from unittest.mock import patch

from app.services.ai_cache import AICache


class TestAICache(unittest.TestCase):

    def setUp(self):

        # Create an independent cache for each test
        self.cache = AICache(max_size=3, ttl=60)

    def test_cache_miss(self):

        self.assertIsNone(self.cache.get("unknown"))

    def test_cache_hit(self):

        self.cache.set("A", {"explanation": "Success"})

        self.assertEqual(
            self.cache.get("A"),
            {"explanation": "Success"}
        )

    def test_same_prompt_same_key(self):

        key1 = self.cache.generate_key("prompt", "model")
        key2 = self.cache.generate_key("prompt", "model")

        self.assertEqual(key1, key2)

    def test_different_prompt_different_key(self):

        key1 = self.cache.generate_key("prompt1", "model")
        key2 = self.cache.generate_key("prompt2", "model")

        self.assertNotEqual(key1, key2)

    def test_different_model_different_key(self):

        key1 = self.cache.generate_key("prompt", "model1")
        key2 = self.cache.generate_key("prompt", "model2")

        self.assertNotEqual(key1, key2)

    def test_lru_eviction(self):

        self.cache.set("A", 1)
        self.cache.set("B", 2)
        self.cache.set("C", 3)

        # Make A recently used
        self.cache.get("A")

        # Adding D should remove B
        self.cache.set("D", 4)

        self.assertIsNone(self.cache.get("B"))
        self.assertEqual(self.cache.get("A"), 1)

    def test_cache_expiration(self):

        # Simulate time without waiting 60 seconds
        with patch(
            "app.services.ai_cache.time.monotonic",
            return_value=100
        ):
            self.cache.set("A", 1)

        with patch(
            "app.services.ai_cache.time.monotonic",
            return_value=161
        ):
            self.assertIsNone(self.cache.get("A"))

    def test_data_protection(self):

        self.cache.set("A", {"value": 10})

        result = self.cache.get("A")
        result["value"] = 99

        # Original cached data must remain unchanged
        self.assertEqual(
            self.cache.get("A")["value"], 10
        )

    def test_clear_cache(self):

        self.cache.set("A", 1)
        self.cache.clear()

        self.assertIsNone(self.cache.get("A"))


if __name__ == "__main__":
    unittest.main()