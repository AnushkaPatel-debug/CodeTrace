import os
import unittest
import httpx

from unittest.mock import patch, MagicMock
from groq import APIConnectionError, APITimeoutError

from app.services.llm_service import LLMService


class TestCloudLLM(unittest.TestCase):

    @patch.dict(os.environ, {"LLM_PROVIDER": "groq"})
    def test_groq_provider(self):

        service = LLMService()

        self.assertEqual(service.provider, "groq")

    @patch.dict(os.environ, {"LLM_PROVIDER": "ollama"})
    def test_ollama_provider(self):

        service = LLMService()

        self.assertEqual(service.provider, "ollama")

    @patch.dict(os.environ, {"LLM_PROVIDER": "invalid"})
    def test_invalid_provider(self):

        with self.assertRaises(ValueError):
            LLMService()

    @patch.dict(os.environ, {
        "LLM_PROVIDER": "groq",
        "GROQ_API_KEY": ""
    })
    def test_missing_api_key(self):

        service = LLMService()

        with self.assertRaises(ValueError):
            service.generate("Test prompt")

    @patch.dict(os.environ, {
        "LLM_PROVIDER": "groq",
        "GROQ_API_KEY": "test-key"
    })
    @patch("app.services.llm_service.Groq")
    def test_groq_generation(self, mock_groq):

        response = MagicMock()

        response.choices[0].message.content = "Test response"

        mock_groq.return_value.chat.completions.create.return_value = response

        service = LLMService()

        self.assertEqual(
            service.generate("Test prompt"),
            "Test response"
        )

    @patch.dict(os.environ, {
        "LLM_PROVIDER": "groq",
        "GROQ_API_KEY": "test-key"
    })
    @patch("app.services.llm_service.Groq")
    def test_groq_connection_failure(self, mock_groq):

        mock_groq.return_value.chat.completions.create.side_effect = (
            APIConnectionError(
                request=httpx.Request("POST", "https://example.com")
            )
        )

        with self.assertRaises(APIConnectionError):
            LLMService().generate("Test prompt")

    @patch.dict(os.environ, {
        "LLM_PROVIDER": "groq",
        "GROQ_API_KEY": "test-key"
    })
    @patch("app.services.llm_service.Groq")
    def test_groq_timeout(self, mock_groq):

        mock_groq.return_value.chat.completions.create.side_effect = (
            APITimeoutError(
                request=httpx.Request("POST", "https://example.com")
            )
        )

        with self.assertRaises(APITimeoutError):
            LLMService().generate("Test prompt")


if __name__ == "__main__":
    unittest.main()