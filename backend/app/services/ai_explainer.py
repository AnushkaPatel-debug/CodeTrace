import requests

from app.services.prompt_builder import PromptBuilder
from app.services.llm_service import LLMService
from app.services.output_validator import OutputValidator
from app.services.fallback_explainer import FallbackExplainer
from app.services.ai_cache import ai_cache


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
            "cached": False,
            "reason": reason,
            "validation_errors": errors or [],
            "explanation": explanation
        }

    def generate_explanation(self, report: dict):

        # Build prompt from original analysis data
        prompt = self.prompt_builder.build_prompt(report)

        # Generate cache key using prompt and model
        cache_key = ai_cache.generate_key(
            prompt,
            self.llm_service.model
        )

        # Check whether explanation already exists
        cached_response = ai_cache.get(cache_key)

        if cached_response is not None:

            # Revalidate against current report
            validation = self.validator.validate(
                cached_response["explanation"],
                report
            )

            if validation["valid"]:

                cached_response["cached"] = True
                cached_response["validation"] = validation

                return cached_response

        try:

            # Generate AI explanation on cache miss
            explanation = self.llm_service.generate(prompt)

        except requests.exceptions.Timeout:

            return self.generate_fallback(
                report,
                "LLM request timed out"
            )

        except requests.exceptions.ConnectionError:

            return self.generate_fallback(
                report,
                "LLM server is unavailable"
            )

        except requests.exceptions.RequestException:

            return self.generate_fallback(
                report,
                "LLM request failed"
            )

        except (KeyError, ValueError, TypeError):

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

        # Never cache failed validation responses
        if not validation["valid"]:

            return self.generate_fallback(
                report,
                "AI output failed validation",
                validation["errors"]
            )

        # Prepare successfully validated response
        result = {
            "model": self.llm_service.model,
            "status": "success",
            "source": "llm",
            "cached": False,
            "validation": validation,
            "explanation": explanation.strip()
        }

        # Store successful response in shared cache
        ai_cache.set(cache_key, result)

        return result