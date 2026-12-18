import unittest
import tempfile
import subprocess

from pathlib import Path
from app.services.change_detector import ChangeDetector


class TestChangeDetector(unittest.TestCase):

    def setUp(self):

        # Create a temporary directory for Git testing
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_path = Path(self.temp_dir.name)

        # Initialize temporary Git repository
        self.run_git(["init"])

        # Configure local Git identity
        self.run_git(["config", "user.name", "CodeTrace"])
        self.run_git(["config", "user.email", "test@example.com"])
        self.run_git(["config", "commit.gpgsign", "false"])

        # Initialize ChangeDetector
        self.engine = ChangeDetector(str(self.repo_path))

    def tearDown(self):

        # Delete temporary repository after each test
        self.temp_dir.cleanup()

    def run_git(self, args):

        # Execute Git commands inside temporary repository
        return subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True
        )

    def commit_file(self, filename, content):

        # Create or update a file
        file = self.repo_path / filename
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(content, encoding="utf-8")

        # Stage and commit the file
        self.run_git(["add", filename])
        self.run_git(["commit", "-m", f"Update {filename}"])

    # -----------------------------------------
    # DAY 7: CHANGE DETECTION TESTS
    # -----------------------------------------

    # Test 1: Changed line detection
    def test_changed_line(self):

        result = self.engine.is_function_changed(
            5, 10, [7]
        )

        self.assertTrue(result)

    # Test 2: Unchanged function
    def test_unchanged_function(self):

        result = self.engine.is_function_changed(
            5, 10, [15, 20]
        )

        self.assertFalse(result)

    # Test 3: Qualified function names
    def test_qualified_function_names(self):

        source = """
class Payment:
    def process(self):
        return 100

class Refund:
    def process(self):
        return 50
"""

        result = self.engine.extract_functions(source)

        self.assertIn("Payment.process", result)
        self.assertIn("Refund.process", result)
        self.assertEqual(len(result), 2)

    # Test 4: Multiple changed functions
    def test_multiple_changed_functions(self):

        source = """
def payment():
    return 100

def refund():
    return 50

def checkout():
    return payment()
"""

        result = self.engine.detect_changed_functions(
            source, [3, 6]
        )

        self.assertEqual(
            set(result),
            {"payment", "refund"}
        )

    # Test 5: Added function
    def test_added_function(self):

        old_source = """
def payment():
    return 100
"""

        new_source = """
def payment():
    return 100

def refund():
    return 50
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [5, 6],
            []
        )

        self.assertEqual(result["added"], ["refund"])
        self.assertEqual(result["deleted"], [])
        self.assertEqual(result["modified"], [])

    # Test 6: Deleted function
    def test_deleted_function(self):

        old_source = """
def payment():
    return 100

def refund():
    return 50
"""

        new_source = """
def payment():
    return 100
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [],
            [5, 6]
        )

        self.assertEqual(result["deleted"], ["refund"])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["modified"], [])

    # Test 7: Modified function
    def test_modified_function(self):

        old_source = """
def payment():
    return 100
"""

        new_source = """
def payment():
    return 200
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [3],
            [3]
        )

        self.assertEqual(result["modified"], ["payment"])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["deleted"], [])

    # Test 8: Merge impact without duplicates
    def test_merge_impact(self):

        old_impact = [
            {"function": "checkout", "distance": 2},
            {"function": "place_order", "distance": 3}
        ]

        new_impact = [
            {"function": "checkout", "distance": 1},
            {"function": "refund", "distance": 2}
        ]

        result = self.engine.merge_impact(
            old_impact, new_impact
        )

        # Convert result into a dictionary
        distances = {
            item["function"]: item["distance"]
            for item in result
        }

        # Verify minimum distance is retained
        self.assertEqual(distances["checkout"], 1)
        self.assertEqual(distances["place_order"], 3)
        self.assertEqual(distances["refund"], 2)
        self.assertEqual(len(result), 3)

    # Test 9: New Git file
    def test_new_git_file(self):

        # Create initial commit
        self.commit_file("README.md", "Initial project")

        source = """
def payment():
    return 100
"""

        # Add a new Python file
        self.commit_file("sample.py", source)

        result = self.engine.analyze_file(
            "sample.py", "HEAD~1", "HEAD"
        )

        self.assertEqual(result["file_status"], "added")
        self.assertEqual(result["added"], ["payment"])

    # Test 10: Deleted Git file
    def test_deleted_git_file(self):

        source = """
def payment():
    return 100
"""

        self.commit_file("sample.py", source)

        # Delete the file and commit the deletion
        self.run_git(["rm", "sample.py"])
        self.run_git(["commit", "-m", "Delete sample"])

        result = self.engine.analyze_file(
            "sample.py", "HEAD~1", "HEAD"
        )

        self.assertEqual(result["file_status"], "deleted")
        self.assertEqual(result["deleted"], ["payment"])

    # Test 11: Automatic function impact
    def test_automatic_function_impact(self):

        old_source = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()
"""

        new_source = old_source.replace(
            "return 100", "return 200"
        )

        # Create two Git commits
        self.commit_file("sample.py", old_source)
        self.commit_file("sample.py", new_source)

        # Generate impact report
        result = self.engine.generate_impact_report(
            "sample.py", "HEAD~1", "HEAD"
        )

        self.assertEqual(result["modified"], ["payment"])

        self.assertEqual(
            result["summary"]["total_affected"], 2
        )

        distances = {
            item["function"]: item["distance"]
            for item in result["affected_functions"]
        }

        self.assertEqual(distances["checkout"], 1)
        self.assertEqual(distances["place_order"], 2)

    # Test 12: Prevent double counting
    def test_no_double_counting(self):

        old_source = """
def validate_card():
    return True

def payment():
    validate_card()
    return 100

def checkout():
    return payment()
"""

        new_source = old_source.replace(
            "return True", "return False"
        ).replace(
            "return 100", "return 200"
        )

        self.commit_file("sample.py", old_source)
        self.commit_file("sample.py", new_source)

        result = self.engine.generate_impact_report(
            "sample.py", "HEAD~1", "HEAD"
        )

        # Verify both modified functions
        self.assertEqual(
            set(result["modified"]),
            {"validate_card", "payment"}
        )

        # Checkout should only be counted once
        self.assertEqual(
            result["summary"]["total_affected"], 1
        )

        self.assertEqual(
            result["affected_functions"],
            [{"function": "checkout", "distance": 1}]
        )

    # -----------------------------------------
    # DAY 8: RISK ANALYSIS INTEGRATION
    # -----------------------------------------

    # Test 13: Automatic risk analysis
    def test_automatic_risk_analysis(self):

        old_source = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()
"""

        new_source = old_source.replace(
            "return 100", "return 200"
        )

        self.commit_file("sample.py", old_source)
        self.commit_file("sample.py", new_source)

        # Generate integrated impact and risk report
        result = self.engine.generate_impact_report(
            "sample.py", "HEAD~1", "HEAD"
        )

        risk = result["risk_analysis"]

        # Verify risk score and classification
        self.assertAlmostEqual(
            risk["risk_score"], 57.16, places=2
        )

        self.assertEqual(risk["risk_level"], "MEDIUM")

        # Verify summary
        self.assertEqual(
            result["summary"]["total_functions"], 3
        )

        self.assertEqual(
            result["summary"]["total_affected"], 2
        )

        # Verify explainable risk factors
        self.assertEqual(len(risk["explanations"]), 5)

    # -----------------------------------------
    # DAY 9: COMPLETE TEST RECOMMENDATION
    # -----------------------------------------

    # Test 14: Complete Git integration
    def test_complete_git_report(self):

        old_source = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()

def refund():
    return 50
"""

        new_source = old_source.replace(
            "return 100", "return 200"
        )

        # Create two Git commits
        self.commit_file("sample.py", old_source)
        self.commit_file("sample.py", new_source)

        # Sample regression tests
        test_source = """
def test_payment():
    assert payment() == 100

def test_checkout():
    assert checkout() == 100

def test_place_order():
    assert place_order() == 100

def test_refund():
    assert refund() == 50
"""

        # Generate complete CodeTrace report
        result = self.engine.generate_complete_report(
            "sample.py",
            test_source,
            "HEAD~1",
            "HEAD"
        )

        # Verify change detection
        self.assertEqual(
            result["modified"], ["payment"]
        )

        # Verify impact analysis
        self.assertEqual(
            result["summary"]["total_affected"], 2
        )

        # Verify risk analysis exists
        self.assertIn("risk_analysis", result)

        # Retrieve test recommendation report
        recommendations = result["test_recommendations"]
        summary = recommendations["summary"]

        # Verify recommendation statistics
        self.assertEqual(summary["total_tests"], 4)

        self.assertEqual(
            summary["recommended_tests"], 3
        )

        self.assertEqual(summary["other_tests"], 1)

        self.assertEqual(
            summary["potential_test_reduction"], 25.0
        )

        # Verify correct test priority ordering
        priorities = [
            test["priority"]
            for test in recommendations["recommended_tests"]
        ]

        self.assertEqual(
            priorities,
            ["CRITICAL", "HIGH", "MEDIUM"]
        )

        # Verify correct test names
        names = [
            test["test_name"]
            for test in recommendations["recommended_tests"]
        ]

        self.assertEqual(
            names,
            [
                "test_payment",
                "test_checkout",
                "test_place_order"
            ]
        )


if __name__ == "__main__":
    unittest.main()