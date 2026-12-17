import unittest
import tempfile
import subprocess
from pathlib import Path

from app.services.change_detector import ChangeDetector


class TestChangeDetector(unittest.TestCase):

    def setUp(self):

        # Create a temporary directory for testing
        self.temp_dir = tempfile.TemporaryDirectory()

        # Automatically remove the directory after each test
        self.addCleanup(self.temp_dir.cleanup)

        # Store the temporary repository path
        self.repo_path = Path(self.temp_dir.name)

        # Initialize a temporary Git repository
        self.run_git(["init"])

        # Configure Git identity for test commits
        self.run_git(["config", "user.name", "Test User"])
        self.run_git(["config", "user.email", "test@example.com"])

        # Initialize the change detection engine
        self.engine = ChangeDetector(str(self.repo_path))

    def run_git(self, args):

        # Execute Git commands inside the temporary repository
        return subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        ).stdout

    def commit_file(self, filename, content):

        # Create or update a file inside the temporary repository
        file_path = self.repo_path / filename

        file_path.write_text(content, encoding="utf-8")

        # Stage the file
        self.run_git(["add", "--", filename])

        # Commit the file
        self.run_git([
            "commit",
            "--no-gpg-sign",
            "-m",
            "Test commit"
        ])

    # TEST 1: Changed line detection
    def test_changed_line(self):

        result = self.engine.is_function_changed(
            4, 6, [5]
        )

        self.assertTrue(result)

    # TEST 2: Unchanged function detection
    def test_unchanged_function(self):

        result = self.engine.is_function_changed(
            4, 6, [9]
        )

        self.assertFalse(result)

    # TEST 3: Qualified function names
    def test_qualified_function_names(self):

        source = """class Payment:
    def process(self):
        pass

class Order:
    def process(self):
        pass
"""

        result = self.engine.extract_functions(source)

        # Verify identical method names are distinguished
        self.assertIn("Payment.process", result)
        self.assertIn("Order.process", result)
        self.assertEqual(len(result), 2)

    # TEST 4: Multiple changed functions
    def test_multiple_changed_functions(self):

        source = """def payment():
    return 100

def checkout():
    payment()

def refund():
    return True
"""

        # Lines 2 and 5 belong to different functions
        result = self.engine.detect_changed_functions(
            source, [2, 5]
        )

        self.assertEqual(
            sorted(result),
            ["checkout", "payment"]
        )

    # TEST 5: Added function classification
    def test_added_function(self):

        old_source = """def payment():
    return 100
"""

        new_source = """def payment():
    return 100

def refund():
    return True
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [3, 4, 5],
            []
        )

        # Only refund should be classified as added
        self.assertEqual(result["added"], ["refund"])
        self.assertEqual(result["deleted"], [])
        self.assertEqual(result["modified"], [])

    # TEST 6: Deleted function classification
    def test_deleted_function(self):

        old_source = """def payment():
    return 100

def refund():
    return True
"""

        new_source = """def payment():
    return 100
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [],
            [3, 4, 5]
        )

        # Only refund should be classified as deleted
        self.assertEqual(result["added"], [])
        self.assertEqual(result["deleted"], ["refund"])
        self.assertEqual(result["modified"], [])

    # TEST 7: Modified function classification
    def test_modified_function(self):

        old_source = """def payment():
    return 100
"""

        new_source = """def payment():
    return 200
"""

        result = self.engine.classify_changes(
            old_source,
            new_source,
            [2],
            [2]
        )

        # Payment exists in both versions but its body changed
        self.assertEqual(result["added"], [])
        self.assertEqual(result["deleted"], [])
        self.assertEqual(result["modified"], ["payment"])

    # TEST 8: Merge old and new impact results
    def test_merge_impact(self):

        old_impact = [
            {"function": "payment", "distance": 1},
            {"function": "checkout", "distance": 3}
        ]

        new_impact = [
            {"function": "checkout", "distance": 2},
            {"function": "place_order", "distance": 3}
        ]

        result = self.engine.merge_impact(
            old_impact, new_impact
        )

        # Convert results into a dictionary for comparison
        actual = {
            item["function"]: item["distance"]
            for item in result
        }

        # Verify duplicates are removed and minimum distances retained
        self.assertEqual(actual, {
            "payment": 1,
            "checkout": 2,
            "place_order": 3
        })

        self.assertEqual(len(result), 3)

    # TEST 9: Newly added Git file
    def test_new_git_file(self):

        # Create the initial commit
        self.commit_file(
            "main.py",
            "print('Hello')\n"
        )

        # Create a new Python file in the second commit
        self.commit_file(
            "payment.py",
            "def payment():\n    return 100\n"
        )

        result = self.engine.analyze_file("payment.py")

        # Verify newly added file and function
        self.assertEqual(result["file_status"], "added")
        self.assertEqual(result["added"], ["payment"])
        self.assertEqual(result["deleted"], [])
        self.assertEqual(result["modified"], [])

    # TEST 10: Deleted Git file
    def test_deleted_git_file(self):

        # Create and commit a Python file
        self.commit_file(
            "payment.py",
            "def payment():\n    return 100\n"
        )

        # Delete the file using Git
        self.run_git(["rm", "payment.py"])

        # Commit the deletion
        self.run_git([
            "commit",
            "--no-gpg-sign",
            "-m",
            "Delete payment file"
        ])

        result = self.engine.analyze_file("payment.py")

        # Verify deleted file and function
        self.assertEqual(result["file_status"], "deleted")
        self.assertEqual(result["deleted"], ["payment"])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["modified"], [])

    # TEST 11: Automatic modified function impact
    def test_automatic_function_impact(self):

        old_source = """def payment():
    return 100

def checkout():
    payment()

def place_order():
    checkout()
"""

        new_source = """def payment():
    return 200

def checkout():
    payment()

def place_order():
    checkout()
"""

        # Create two historical commits
        self.commit_file("payment.py", old_source)
        self.commit_file("payment.py", new_source)

        # Automatically detect changes and affected callers
        result = self.engine.generate_impact_report(
            "payment.py"
        )

        self.assertEqual(result["modified"], ["payment"])

        self.assertEqual(
            result["summary"]["total_changed"], 1
        )

        self.assertEqual(
            result["summary"]["total_affected"], 2
        )

        # Verify direct and indirect impact distances
        affected = {
            item["function"]: item["distance"]
            for item in result["affected_functions"]
        }

        self.assertEqual(affected, {
            "checkout": 1,
            "place_order": 2
        })

    # TEST 12: Complete report without double counting
    def test_no_double_counting(self):

        old_source = """def validate_card():
    return False

def payment():
    validate_card()
    return 100

def checkout():
    payment()
"""

        new_source = """def validate_card():
    return True

def payment():
    validate_card()
    return 200

def checkout():
    payment()
"""

        # Commit both versions
        self.commit_file("payment.py", old_source)
        self.commit_file("payment.py", new_source)

        # Generate the complete automatic report
        result = self.engine.generate_impact_report(
            "payment.py"
        )

        # Verify both modified functions
        self.assertEqual(
            result["modified"],
            ["payment", "validate_card"]
        )

        self.assertEqual(
            result["summary"]["total_changed"], 2
        )

        # Only checkout should be counted as affected
        self.assertEqual(
            result["summary"]["total_affected"], 1
        )

        self.assertEqual(
            result["affected_functions"],
            [{"function": "checkout", "distance": 1}]
        )


# Allow direct execution of the testing file
if __name__ == "__main__":
    unittest.main()



def test_automatic_risk_analysis(self):

        # Original source code
        old_source = """
def payment():
    return 100

def checkout():
    return payment()

def place_order():
    return checkout()
"""

        # Modify the payment function
        new_source = old_source.replace(
            "return 100", "return 200"
        )

        # Create two Git commits
        self.commit_file("sample.py", old_source)
        self.commit_file("sample.py", new_source)

        # Automatically generate impact and risk report
        result = self.engine.generate_impact_report(
            "sample.py", "HEAD~1", "HEAD"
        )

        # Extract risk analysis
        risk = result["risk_analysis"]

        # Verify risk score and classification
        self.assertEqual(risk["risk_score"], 57.16)
        self.assertEqual(risk["risk_level"], "MEDIUM")

        # Verify impact information
        self.assertEqual(
            result["summary"]["total_functions"], 3
        )

        self.assertEqual(
            result["summary"]["total_affected"], 2
        )

        # Verify explanations
        self.assertEqual(len(risk["explanations"]), 5)