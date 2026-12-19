import os
import requests
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path

# Load backend environment variables
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


class LLMService:

    def __init__(self, model="qwen2.5-coder:3b"):

        # Select AI provider
        self.provider = os.getenv(
            "LLM_PROVIDER", "ollama"
        ).strip().lower()

        # Configure provider-specific model
        if self.provider == "groq":
            self.model = os.getenv(
                "GROQ_MODEL", "openai/gpt-oss-20b"
            )

        elif self.provider == "ollama":
            self.model = model

        else:
            raise ValueError("Unsupported LLM provider")

        # Configure local Ollama URL
        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://127.0.0.1:11434"
        ).rstrip("/")

    def generate(self, prompt: str):

        # Route request to selected provider
        if self.provider == "groq":
            return self.generate_groq(prompt)

        return self.generate_ollama(prompt)

    def generate_ollama(self, prompt: str):

        # Prepare Ollama request
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 300
            }
        }

        response = requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        return response.json()["response"]

    def generate_groq(self, prompt: str):

        # Retrieve secret API key
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("Groq API key is missing")

        # Initialize Groq client
        client = Groq(
            api_key=api_key,
            timeout=60,
            max_retries=0
        )

        # Generate AI explanation
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            max_completion_tokens=2048
        )

        return response.choices[0].message.content or ""