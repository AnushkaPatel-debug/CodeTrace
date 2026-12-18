import requests


class LLMService:

    def __init__(self, model="qwen2.5-coder:3b"):

        # Selected local AI model
        self.model = model

        # Ollama server address
        self.base_url = "http://127.0.0.1:11434"

    def generate(self, prompt: str):

        # Prepare API request
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 300
            }
        }

        # Send independent request to Ollama
        response = requests.post(
            f"{self.base_url}/api/generate",
            json=payload,
            timeout=120
        )

        # Check for HTTP errors
        response.raise_for_status()

        # Extract generated response
        result = response.json()

        return result["response"]