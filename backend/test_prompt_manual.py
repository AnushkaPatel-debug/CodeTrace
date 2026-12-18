import json

from app.services.prompt_builder import PromptBuilder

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

builder = PromptBuilder()

context = builder.extract_context(report)

print(json.dumps(context, indent=4))

builder = PromptBuilder()

# Generate dynamic prompt
prompt = builder.build_prompt(report)

print("GENERATED PROMPT:")
print("-" * 50)
print(prompt)