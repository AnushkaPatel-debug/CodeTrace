import os
import time

from app.services.change_detector import ChangeDetector
from app.services.ai_explainer import AIExplainer
from app.services.ai_cache import ai_cache


repo_path = os.path.expanduser("~/Desktop/CodeTrace-demo")

engine = ChangeDetector(repo_path)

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

# Clear cache for a fair initial measurement
ai_cache.clear()

# 1. Measure static analysis
start = time.perf_counter()

report = engine.generate_complete_report(
    "sample.py",
    test_source,
    "HEAD~1",
    "HEAD"
)

static_time = time.perf_counter() - start

# 2. Measure uncached AI generation
ai_engine = AIExplainer()

start = time.perf_counter()

first_result = ai_engine.generate_explanation(report)

uncached_time = time.perf_counter() - start

# 3. Measure repeated AI request
start = time.perf_counter()

second_result = ai_engine.generate_explanation(report)

cached_time = time.perf_counter() - start

# Display benchmark results
print("\n===== CODETRACE PERFORMANCE BENCHMARK =====\n")

print(f"Static analysis: {static_time:.6f} seconds")

print(f"First AI request: {uncached_time:.6f} seconds")
print(f"First AI source: {first_result['source']}")
print(f"First request cached: {first_result['cached']}")

print(f"\nSecond AI request: {cached_time:.6f} seconds")
print(f"Second AI source: {second_result['source']}")
print(f"Second request cached: {second_result['cached']}")

# Calculate improvement only on a genuine cache hit
if second_result["cached"] and cached_time > 0:

    speedup = uncached_time / cached_time

    reduction = (
        (uncached_time - cached_time) / uncached_time
    ) * 100

    print(f"\nAI speedup: {speedup:.2f}x")
    print(f"AI latency reduction: {reduction:.4f}%")

else:

    print("\nNo cache hit. Benchmark inconclusive.")

print("\n==========================================")