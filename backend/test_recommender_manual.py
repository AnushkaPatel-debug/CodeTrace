import json
from app.services.test_recommender import TestRecommender

# Application source code
source_code = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
"""

# Test source code
test_source = """
def test_place_order():
    assert place_order() == 100

def test_refund():
    assert refund() == 50

def test_checkout():
    assert checkout() == 100

def test_payment():
    assert payment() == 100
"""

# Initialize recommendation engine
engine = TestRecommender(test_source)

# Changed functions
changed = ["payment"]

# Affected functions with dependency distances
affected = [
    {"function": "checkout", "distance": 1},
    {"function": "place_order", "distance": 2}
]

# Generate complete report
result = engine.generate_report(
    source_code, changed, affected
)

# Display report
print(json.dumps(result, indent=4))