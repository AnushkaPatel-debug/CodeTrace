import json
import subprocess
import tempfile
import unittest

from pathlib import Path

from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_graph import RepositoryGraph
from app.services.repository_report import RepositoryReport


class TestRepositoryAnalysis(unittest.TestCase):

    @classmethod
    def git(cls, *args):

        result = subprocess.run(
            [
                "git",
                "-C",
                str(cls.repo_path),
                "-c", "commit.gpgsign=false",
                "-c", "core.hooksPath=/dev/null",
                *args
            ],
            capture_output=True,
            text=True,
            check=True
        )

        return result.stdout.strip()

    @classmethod
    def setUpClass(cls):

        # Create an isolated temporary repository

        cls.temp_dir = tempfile.TemporaryDirectory()

        cls.addClassCleanup(cls.temp_dir.cleanup)

        cls.repo_path = Path(cls.temp_dir.name)

        cls.git("init", "--quiet")
        cls.git("config", "user.name", "CodeTrace Test")
        cls.git("config", "user.email", "test@example.com")

        # Base version

        (cls.repo_path / "helpers.py").write_text(
            """
def multiply(value):
    return value * 2


def obsolete(value):
    return value


def stable():
    return "unchanged"
""",
            encoding="utf-8"
        )

        (cls.repo_path / "service.py").write_text(
            """
from helpers import multiply


def process(value):
    return multiply(value)


def publish(value):
    return process(value)
""",
            encoding="utf-8"
        )

        (cls.repo_path / "test_service.py").write_text(
            """
from service import process
from helpers import stable


def test_process():
    assert process(3) == 6


def test_stable():
    assert stable() == "unchanged"
""",
            encoding="utf-8"
        )

        cls.git("add", ".")

        cls.git(
            "commit",
            "-m",
            "Initial test repository"
        )

        cls.base_commit = cls.git("rev-parse", "HEAD")

        # Target version

        (cls.repo_path / "helpers.py").write_text(
            """
def multiply(value):
    return value * 3


def stable():
    return "unchanged"


def new_function():
    return 100
""",
            encoding="utf-8"
        )

        cls.git("add", ".")

        cls.git(
            "commit",
            "-m",
            "Modify helper functions"
        )

        cls.target_commit = cls.git("rev-parse", "HEAD")

        cls.analyzer = RepositoryAnalyzer(
            str(cls.repo_path),
            cls.base_commit,
            cls.target_commit
        )

        cls.report = RepositoryReport(
            cls.analyzer
        ).generate_report()

    # Test 1: Changed files

    def test_changed_files(self):

        changed = self.analyzer.get_changed_files()

        self.assertIn(
            {
                "file_path": "helpers.py",
                "status": "modified"
            },
            changed
        )

    # Test 2: Modified functions

    def test_modified_function(self):

        changes = self.analyzer.get_function_changes()

        self.assertIn(
            "helpers.py::multiply",
            changes["modified"]
        )

    # Test 3: Added functions

    def test_added_function(self):

        changes = self.analyzer.get_function_changes()

        self.assertIn(
            "helpers.py::new_function",
            changes["added"]
        )

    # Test 4: Deleted functions

    def test_deleted_function(self):

        changes = self.analyzer.get_function_changes()

        self.assertIn(
            "helpers.py::obsolete",
            changes["deleted"]
        )

    # Test 5: Unchanged functions

    def test_unchanged_function(self):

        changes = self.analyzer.get_function_changes()

        self.assertNotIn(
            "helpers.py::stable",
            changes["modified"]
        )

    # Test 6: Cross-file dependency

    def test_cross_file_dependency(self):

        builder = RepositoryGraph(self.analyzer)

        graph = builder.build(self.target_commit)

        self.assertTrue(
            graph.has_edge(
                "service.py::process",
                "helpers.py::multiply"
            )
        )

    # Test 7: Direct impact propagation

    def test_direct_impact(self):

        affected = {
            item["function"]: item["distance"]
            for item in self.report["affected_functions"]
        }

        self.assertEqual(
            affected.get("service.py::process"),
            1
        )

    # Test 8: Indirect impact propagation

    def test_indirect_impact(self):

        affected = {
            item["function"]: item["distance"]
            for item in self.report["affected_functions"]
        }

        self.assertEqual(
            affected.get("service.py::publish"),
            2
        )

    # Test 9: Relevant test prioritization

    def test_relevant_test_prioritized(self):

        tests = self.report[
            "test_recommendations"
        ]["recommended_tests"]

        names = [
            test["test_name"]
            for test in tests
        ]

        self.assertIn(
            "test_service.py::test_process",
            names
        )

    # Test 10: Unrelated test prioritization

    def test_unrelated_test_not_prioritized(self):

        tests = self.report[
            "test_recommendations"
        ]["recommended_tests"]

        names = [
            test["test_name"]
            for test in tests
        ]

        self.assertNotIn(
            "test_service.py::test_stable",
            names
        )

    # Test 11: API report serialization

    def test_json_serialization(self):

        serialized = json.dumps(self.report)

        self.assertTrue(serialized)


if __name__ == "__main__":
    unittest.main()