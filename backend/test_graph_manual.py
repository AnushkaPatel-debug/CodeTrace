import json

from app.services.dependency_graph import DependencyGraph


source_code = """
def validate_card():
    return True

def payment():
    validate_card()

def checkout():
    payment()

def place_order():
    checkout()

def send_email():
    print("Email sent")
"""

engine = DependencyGraph(source_code)

result = engine.analyze()

print(json.dumps(result, indent=4))