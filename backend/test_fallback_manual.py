import json

from app.services.fallback_explainer import FallbackExplainer
from app.services.output_validator import OutputValidator


report = {
    "added": [],
    "modified": ["payment"],
    "deleted": [],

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

engine = FallbackExplainer()

# Generate explanation without AI
explanation = engine.generate_explanation(report)

print("FALLBACK EXPLANATION:")
print("-" * 50)
print(explanation)

# Validate generated explanation
validator = OutputValidator()

result = validator.validate(explanation, report)

print("\nVALIDATION RESULT:")
print(json.dumps(result, indent=4))