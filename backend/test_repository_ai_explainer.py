import unittest
import requests

from unittest.mock import Mock, patch

from app.services.repository_ai_explainer import (
    generate_repository_insights
)


class TestRepositoryAIExplainer(unittest.TestCase):

    def setUp(self):

        self.report = {
            "repository_url": "https://github.com/example/test",

            "added": [],
            "modified": ["helpers.py::multiply"],
            "deleted": [],

            "summary": {
                "total_changed": 1,
                "total_affected": 1
            },

            "affected_functions": [
                {
                    "function": "service.py::process",
                    "distance": 1
                }
            ],

            "risk_analysis": {
                "risk_score": 29.03,
                "risk_level": "LOW"
            },

            "test_recommendations": {
                "summary": {
                    "recommended_tests": 1,
                    "total_tests": 2
                },

                "recommended_tests": [
                    {
                        "test_name": "test_service.py::test_process",
                        "priority": "HIGH"
                    }
                ]
            },

            "skipped_files": []
        }

        # Simulate the language model

        self.llm = Mock()
        self.llm.provider = "ollama"
        self.llm.model = "test-model"

        # Simulate deterministic fallback

        self.fallback = Mock(
            return_value={
                "status": "fallback",
                "source": "deterministic"
            }
        )

        # Isolate the AI cache

        cache_patch = patch(
            "app.services.repository_ai_explainer.ai_cache"
        )

        self.cache = cache_patch.start()

        self.addCleanup(cache_patch.stop)

        self.cache.get.return_value = None
        self.cache.generate_key.return_value = "test-key"

        # Isolate rate limiting

        quota_patch = patch(
            "app.services.repository_ai_explainer.allow_ai_call",
            return_value=True
        )

        self.quota = quota_patch.start()

        self.addCleanup(quota_patch.stop)

    def generate(self):

        return generate_repository_insights(
            self.report,
            self.llm,
            self.fallback
        )

    # Test 1: Valid response

    def test_valid_selection(self):

        self.llm.generate.return_value = (
            '{"review_order": ["R1", "R2"]}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "success")

        self.assertTrue(result["validation"]["valid"])

        self.assertEqual(
            result["validation"]["selected_actions"],
            ["R1", "R2"]
        )

        self.assertIn(
            "Risk score: 29.03/100",
            result["explanation"]
        )

        self.fallback.assert_not_called()

        self.cache.set.assert_called_once()

    # Test 2: Hallucinated action ID

    def test_unknown_action(self):

        self.llm.generate.return_value = (
            '{"review_order": ["R999"]}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

        self.cache.set.assert_not_called()

    # Test 3: Duplicate actions

    def test_duplicate_actions(self):

        self.llm.generate.return_value = (
            '{"review_order": ["R1", "R1"]}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 4: Malformed JSON

    def test_malformed_response(self):

        self.llm.generate.return_value = "Invalid JSON response"

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 5: Invented response fields

    def test_unexpected_fields(self):

        self.llm.generate.return_value = (
            '{"review_order": ["R1"], '
            '"risk_score": 100}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 6: Empty selection

    def test_empty_selection(self):

        self.llm.generate.return_value = (
            '{"review_order": []}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 7: Too many actions

    def test_too_many_actions(self):

        self.llm.generate.return_value = (
            '{"review_order": '
            '["R1", "R2", "R3", "R4", "R5"]}'
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 8: AI server failure

    def test_connection_failure(self):

        self.llm.generate.side_effect = (
            requests.exceptions.ConnectionError()
        )

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

    # Test 9: Quota exceeded

    def test_quota_exceeded(self):

        self.quota.return_value = False

        result = self.generate()

        self.assertEqual(result["status"], "fallback")

        self.llm.generate.assert_not_called()

    # Test 10: Cached response

    def test_cached_response(self):

        self.cache.get.return_value = {
            "status": "success",
            "source": "llm",
            "cached": False,
            "validation": {
                "valid": True,
                "selected_actions": ["R1"]
            }
        }

        result = self.generate()

        self.assertTrue(result["cached"])

        self.llm.generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()