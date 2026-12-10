import json
from app.services.impact_analyzer import ImpactAnalyzer

source_code = """
def validate_card():
    pass

def payment():
    validate_card()

def checkout():
    payment()

def place_order():
    checkout()
"""

engine = ImpactAnalyzer(source_code)

# Generate a complete impact analysis report
result = engine.generate_report("validate_card")
print(json.dumps(result, indent=4))