import unittest
import requests

from unittest.mock import patch

from app.services.prompt_builder import PromptBuilder
from app.services.output_validator import OutputValidator
from app.services.fallback_explainer import FallbackExplainer
from app.services.ai_explainer import AIExplainer


class TestAIEngine(unittest.TestCase):

    def setUp(self):

        # Sample deterministic analysis report
        self.report = {
            "added": [],
            "modified": ["payment"],
            "deleted": [],

            "affected_functions": [
                {
                    "function": "checkout",
                    "distance": 1
                },
                {
                    "function": "place_order",
                    "distance": 2
                }
            ],

            "risk_analysis": {
                "risk_score": 50.5,
                "risk_level": "MEDIUM"
            },

            "test_recommendations": {
                "recommended_tests": [
                    {
                        "test_name": "test_payment",
                        "priority": "CRITICAL"
                    },
                    {
                        "test_name": "test_checkout",
                        "priority": "HIGH"
                    },
                    {
                        "test_name": "test_place_order",
                        "priority": "MEDIUM"
                    }
                ]
            }
        }

        # Initialize all AI components
        self.builder = PromptBuilder()
        self.validator = OutputValidator()
        self.fallback = FallbackExplainer()
        self.engine = AIExplainer()

    # Test 1: Context extraction
    def test_context_extraction(self):

        context = self.builder.extract_context(self.report)

        self.assertEqual(
            context["modified_functions"],
            ["payment"]
        )

        self.assertEqual(context["risk_score"], 50.5)

    # Test 2: Direct impact extraction
    def test_direct_impact_extraction(self):

        context = self.builder.extract_context(self.report)

        self.assertEqual(
            context["direct_impact"],
            ["checkout"]
        )

    # Test 3: Indirect impact extraction
    def test_indirect_impact_extraction(self):

        context = self.builder.extract_context(self.report)

        self.assertEqual(
            context["indirect_impact"],
            ["place_order"]
        )

    # Test 4: Prompt generation
    def test_prompt_generation(self):

        prompt = self.builder.build_prompt(self.report)

        self.assertIn("payment", prompt)
        self.assertIn("50.5", prompt)
        self.assertIn("MEDIUM", prompt)
        self.assertIn("test_payment", prompt)
    # Test 5: Valid explanation
    def test_valid_explanation(self):
        explanation = self.fallback.generate_explanation(self.report)
        result = self.validator.validate(explanation, self.report)
        self.assertTrue(result["valid"])

    # Test 6: Missing sections
    def test_missing_sections(self):
        result = self.validator.validate_sections("Change Summary:")
        self.assertFalse(result["valid"])

    # Test 7: Incorrect risk score
    def test_incorrect_risk_score(self):
        explanation = self.fallback.generate_explanation(self.report)
        explanation = explanation.replace("50.5", "90.0")
        result = self.validator.validate(explanation, self.report)
        self.assertFalse(result["valid"])

    # Test 8: Incorrect impact classification
    def test_incorrect_impact(self):
        explanation = self.fallback.generate_explanation(self.report)
        explanation = explanation.replace(
            "Direct Impact:\ncheckout",
            "Direct Impact:\nplace_order"
        )
        result = self.validator.validate(explanation, self.report)
        self.assertFalse(result["valid"])

    # Test 9: Incorrect test priority
    def test_incorrect_priority(self):
        explanation = self.fallback.generate_explanation(self.report)
        explanation = explanation.replace(
            "test_payment: CRITICAL",
            "test_payment: LOW"
        )
        result = self.validator.validate(explanation, self.report)
        self.assertFalse(result["valid"])

    # Test 10: Deterministic fallback
    def test_fallback_generation(self):
        explanation = self.fallback.generate_explanation(self.report)
        self.assertIn("payment", explanation)
        self.assertIn("50.5", explanation)
        self.assertIn("test_payment: CRITICAL", explanation)

    # Test 11: Successful AI response
    def test_ai_success(self):
        explanation = self.fallback.generate_explanation(self.report)

        with patch.object(
            self.engine.llm_service,
            "generate",
            return_value=explanation
        ):
            result = self.engine.generate_explanation(self.report)

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["source"], "llm")

    # Test 12: Connection failure
    def test_connection_failure(self):
        with patch.object(
            self.engine.llm_service,
            "generate",
            side_effect=requests.exceptions.ConnectionError
        ):
            result = self.engine.generate_explanation(self.report)

        self.assertEqual(result["status"], "fallback")
        self.assertEqual(result["source"], "deterministic")

    # Test 13: Request timeout
    def test_timeout(self):
        with patch.object(
            self.engine.llm_service,
            "generate",
            side_effect=requests.exceptions.Timeout
        ):
            result = self.engine.generate_explanation(self.report)

        self.assertEqual(result["status"], "fallback")

    # Test 14: Invalid AI output
    def test_invalid_ai_output(self):
        with patch.object(
            self.engine.llm_service,
            "generate",
            return_value="Invalid explanation"
        ):
            result = self.engine.generate_explanation(self.report)

        self.assertEqual(result["status"], "fallback")
        self.assertTrue(result["validation_errors"])

    # Test 15: Empty AI response
    def test_empty_response(self):
        with patch.object(
            self.engine.llm_service,
            "generate",
            return_value=""
        ):
            result = self.engine.generate_explanation(self.report)

        self.assertEqual(result["status"], "fallback")

if __name__ == "__main__":
    unittest.main()