import requests

from app.services.prompt_builder import PromptBuilder
from app.services.llm_service import LLMService
from app.services.output_validator import OutputValidator
from app.services.fallback_explainer import FallbackExplainer


class AIExplainer:

    def __init__(self):

        # Initialize all four services
        self.prompt_builder = PromptBuilder()
        self.llm_service = LLMService()
        self.validator = OutputValidator()
        self.fallback = FallbackExplainer()

    def generate_fallback(self, report, reason, errors=None):

        # Generate deterministic explanation
        explanation = self.fallback.generate_explanation(report)

        return {
            "model": None,
            "status": "fallback",
            "source": "deterministic",
            "reason": reason,
            "validation_errors": errors or [],
            "explanation": explanation
        }

    def generate_explanation(self, report: dict):

        # Build prompt from original analysis data
        prompt = self.prompt_builder.build_prompt(report)

        try:

            # Generate AI explanation
            explanation = self.llm_service.generate(prompt)

        except requests.exceptions.Timeout:

            # Handle request timeout
            return self.generate_fallback(
                report,
                "LLM request timed out"
            )

        except requests.exceptions.ConnectionError:

            # Handle unavailable Ollama server
            return self.generate_fallback(
                report,
                "LLM server is unavailable"
            )

        except requests.exceptions.RequestException:

            # Handle other HTTP request failures
            return self.generate_fallback(
                report,
                "LLM request failed"
            )

        except (KeyError, ValueError, TypeError):

            # Handle malformed LLM responses
            return self.generate_fallback(
                report,
                "Invalid LLM response"
            )

        # Handle empty or unexpected responses
        if not isinstance(explanation, str) or not explanation.strip():

            return self.generate_fallback(
                report,
                "Empty or invalid AI explanation"
            )

        # Validate generated explanation
        validation = self.validator.validate(
            explanation, report
        )

        # Switch to fallback if validation fails
        if not validation["valid"]:

            return self.generate_fallback(
                report,
                "AI output failed validation",
                validation["errors"]
            )

        # Return AI explanation if checks pass
        return {
            "model": self.llm_service.model,
            "status": "success",
            "source": "llm",
            "validation": validation,
            "explanation": explanation.strip()
        }