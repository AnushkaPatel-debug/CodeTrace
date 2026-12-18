import unittest
from app.services.test_recommender import TestRecommender


class TestRecommendationEngine(unittest.TestCase):

    def setUp(self):

        # Sample application source code
        self.source_code = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
"""

        # Sample regression tests
        self.test_source = """
def test_payment():
    assert payment() == 100

def test_checkout():
    assert checkout() == 100

def test_place_order():
    assert place_order() == 100

def test_refund():
    assert refund() == 50
"""

        # Initialize engine before every test
        self.engine = TestRecommender(self.test_source)

    def test_discover_tests(self):

        result = self.engine.discover_tests()

        # Verify total discovered tests
        self.assertEqual(len(result), 4)

    def test_ignore_helper_functions(self):

        engine = TestRecommender("""
def helper():
    return 10

def test_payment():
    payment()
""")

        result = engine.discover_tests()

        # Helper should not be discovered
        self.assertNotIn("helper", result)
        self.assertIn("test_payment", result)

    def test_duplicate_test_names(self):

        engine = TestRecommender("""
class TestPayment:
    def test_success(self):
        payment()

class TestRefund:
    def test_success(self):
        refund()
""")

        result = engine.discover_tests()

        # Both qualified names should exist
        self.assertEqual(len(result), 2)
        self.assertIn("TestPayment.test_success", result)
        self.assertIn("TestRefund.test_success", result)
    def test_extract_calls(self):

        result = self.engine.discover_tests()

        # Verify extracted function calls
        self.assertEqual(
            result["test_payment"]["calls"],
            ["payment"]
        )

    def test_function_mapping(self):

        result = self.engine.map_tests_to_functions(
            self.source_code
        )

        # Verify correct source function mapping
        self.assertEqual(
            result["test_checkout"],
            ["checkout"]
        )


    def test_relevant_tests(self):

        result = self.engine.identify_relevant_tests(
            self.source_code,
            ["payment"],
            ["checkout", "place_order"]
        )

        # Verify only relevant tests are recommended
        self.assertEqual(len(result), 3)

        names = [test["test_name"] for test in result]

        self.assertNotIn("test_refund", names)


    def test_critical_priority(self):

        result = self.engine.calculate_priority(
            ["payment"], ["payment"], {}
        )

        # Changed functions receive critical priority
        self.assertEqual(result, "CRITICAL")

    def test_high_priority(self):

        result = self.engine.calculate_priority(
            ["checkout"],
            ["payment"],
            {"checkout": 1}
        )

        # Directly affected functions receive high priority
        self.assertEqual(result, "HIGH")

    def test_medium_priority(self):

        result = self.engine.calculate_priority(
            ["place_order"],
            ["payment"],
            {"place_order": 2}
        )

        # Indirectly affected functions receive medium priority
        self.assertEqual(result, "MEDIUM")

    def test_low_priority(self):

        result = self.engine.calculate_priority(
            ["refund"], ["payment"], {}
        )

        # Functions with no identified impact receive low priority
        self.assertEqual(result, "LOW")

    def test_multiple_function_priority(self):

        result = self.engine.calculate_priority(
            ["checkout", "payment"],
            ["payment"],
            {"checkout": 1}
        )

        # Always select the highest applicable priority
        self.assertEqual(result, "CRITICAL")

    def test_test_reduction(self):

        result = self.engine.calculate_test_reduction(
            100, 25
        )

        # Verify percentage calculation
        self.assertEqual(result, 75.0)



    def test_zero_tests(self):

        result = self.engine.calculate_test_reduction(
            0, 0
        )

        # Verify division by zero is prevented
        self.assertEqual(result, 0.0)


    def test_invalid_test_counts(self):

        # Recommended tests cannot exceed total tests
        with self.assertRaises(ValueError):
            self.engine.calculate_test_reduction(10, 15)

    def test_complete_report(self):

        result = self.engine.generate_report(
            self.source_code,
            ["payment"],
            [
                {"function": "checkout", "distance": 1},
                {"function": "place_order", "distance": 2}
            ]
        )

        # Verify report statistics
        summary = result["summary"]

        self.assertEqual(summary["total_tests"], 4)
        self.assertEqual(summary["recommended_tests"], 3)
        self.assertEqual(summary["other_tests"], 1)
        self.assertEqual(
            summary["potential_test_reduction"], 25.0
        )

        # Verify correct priority ordering
        priorities = [
            test["priority"]
            for test in result["recommended_tests"]
        ]

        self.assertEqual(
            priorities,
            ["CRITICAL", "HIGH", "MEDIUM"]
        )