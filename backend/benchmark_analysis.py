import os
import time

from app.services.change_detector import ChangeDetector

# Locate our sample Git repository
repo_path = os.path.expanduser("~/Desktop/CodeTrace-demo")

engine = ChangeDetector(repo_path)

# Sample regression tests
test_source = """
def test_payment():
    payment()

def test_checkout():
    checkout()

def test_place_order():
    place_order()

def test_refund():
    refund()
"""

# Measure static analysis
start = time.perf_counter()

report = engine.generate_complete_report(
    "sample.py",
    test_source,
    "HEAD~1",
    "HEAD"
)

static_time = time.perf_counter() - start

print(f"Static analysis: {static_time:.4f} seconds", flush=True)

# Measure complete analysis including AI
start = time.perf_counter()

report = engine.generate_intelligent_report(
    "sample.py",
    test_source,
    "HEAD~1",
    "HEAD"
)

total_time = time.perf_counter() - start

print(f"Complete analysis: {total_time:.4f} seconds")
print(f"Estimated AI overhead: {total_time - static_time:.4f} seconds")
print(f"AI source: {report['ai_explanation']['source']}")