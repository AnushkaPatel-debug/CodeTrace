import json

from app.services.ai_explainer import AIExplainer


# Sample CodeTrace analysis report
report = {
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

# Initialize AI explanation engine
engine = AIExplainer()

# Generate explanation automatically
result = engine.generate_explanation(report)

# Display structured response
print(json.dumps(result, indent=4))