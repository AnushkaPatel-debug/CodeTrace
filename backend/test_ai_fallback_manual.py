import json
import requests

from unittest.mock import patch
from app.services.ai_explainer import AIExplainer


report = {
    "modified": ["payment"],

    "affected_functions": [
        {"function": "checkout", "distance": 1},
        {"function": "place_order", "distance": 2}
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
            }
        ]
    }
}

engine = AIExplainer()

# Simulate an unavailable Ollama server
with patch.object(
    engine.llm_service,
    "generate",
    side_effect=requests.exceptions.ConnectionError
):

    result = engine.generate_explanation(report)

print(json.dumps(result, indent=4))