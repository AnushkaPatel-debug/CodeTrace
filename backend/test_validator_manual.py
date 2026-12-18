import json

from app.services.output_validator import OutputValidator

validator = OutputValidator()

# Test 1: Complete explanation
valid_explanation = """
Change Summary:
payment has been modified.

Direct Impact:
checkout

Indirect Impact:
place_order

Risk Explanation:
50.5 MEDIUM

Testing Recommendation:
test_payment
"""

# Test 2: Incomplete explanation
invalid_explanation = """
Change Summary:
payment has been modified.

Direct Impact:
checkout
"""

print("TEST 1: Complete explanation")

print(json.dumps(
    validator.validate_sections(valid_explanation),
    indent=4
))

print("\nTEST 2: Incomplete explanation")

print(json.dumps(
    validator.validate_sections(invalid_explanation),
    indent=4
))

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
            {"test_name": "test_payment"}
        ]
    }
}

# Correct AI response
correct_response = """
payment has been modified.
checkout is directly affected.
place_order is indirectly affected.
Risk score: 50.5 MEDIUM
Recommended test: test_payment
"""

# Incorrect AI response
incorrect_response = """
payment has been modified.
checkout is affected.
Risk score: 90 HIGH
Recommended test: test_refund
"""

print("\nTEST 3: Correct facts")

print(json.dumps(
    validator.validate_facts(correct_response, report),
    indent=4
))

print("\nTEST 4: Incorrect facts")

print(json.dumps(
    validator.validate_facts(incorrect_response, report),
    indent=4
))

# Test 5: Correct impact classification

correct_impact = """
Direct Impact:
checkout

Indirect Impact:
place_order
"""

# Test 6: Reversed impact classification

incorrect_impact = """
Direct Impact:
place_order

Indirect Impact:
checkout
"""

print("\nTEST 5: Correct impact classification")

print(json.dumps(
    validator.validate_impact(correct_impact, report),
    indent=4
))

print("\nTEST 6: Incorrect impact classification")

print(json.dumps(
    validator.validate_impact(incorrect_impact, report),
    indent=4
))


priority_report = {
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

# Test 7: Correct priorities
correct_priorities = """
Testing Recommendation:
test_payment: CRITICAL
test_checkout: HIGH
test_place_order: MEDIUM
"""

# Test 8: Incorrect priorities
incorrect_priorities = """
Testing Recommendation:
test_payment: LOW
test_checkout: MEDIUM
test_place_order: MEDIUM
"""

print("\nTEST 7: Correct priorities")

print(json.dumps(
    validator.validate_priorities(
        correct_priorities,
        priority_report
    ),
    indent=4
))

print("\nTEST 8: Incorrect priorities")

print(json.dumps(
    validator.validate_priorities(
        incorrect_priorities,
        priority_report
    ),
    indent=4
))

# Complete report containing all required facts
combined_report = {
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
            }
        ]
    }
}

# Test 9: Correct complete explanation
correct_complete = """
Change Summary:
payment has been modified.

Direct Impact:
checkout

Indirect Impact:
place_order

Risk Explanation:
Risk score: 50.5 MEDIUM

Testing Recommendation:
test_payment: CRITICAL
"""

# Test 10: Incorrect complete explanation
incorrect_complete = """
Change Summary:
payment has been modified.

Direct Impact:
place_order

Indirect Impact:
checkout

Risk Explanation:
Risk score: 90 HIGH

Testing Recommendation:
test_payment: LOW
"""

print("\nTEST 9: Combined valid explanation")

print(json.dumps(
    validator.validate(correct_complete, combined_report),
    indent=4
))

print("\nTEST 10: Combined invalid explanation")

print(json.dumps(
    validator.validate(incorrect_complete, combined_report),
    indent=4
))