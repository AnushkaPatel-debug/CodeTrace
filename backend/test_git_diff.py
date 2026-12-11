import unittest
import tempfile
import subprocess
from pathlib import Path

from app.services.git_diff import GitDiffAnalyzer


class TestGitDiffAnalyzer(unittest.TestCase):

    def setUp(self):

        # Create a temporary directory for testing
        self.temp_dir = tempfile.TemporaryDirectory()

        # Automatically clean up after each test
        self.addCleanup(self.temp_dir.cleanup)

        # Store the temporary repository path
        self.repo_path = Path(self.temp_dir.name)

        # Initialize a temporary Git repository
        self.run_git(["init"])

        # Configure Git identity for test commits
        self.run_git(["config", "user.name", "Test User"])
        self.run_git(["config", "user.email", "test@example.com"])
    def run_git(self, args):

        # Execute Git inside the temporary repository
        return subprocess.run(
            ["git", *args],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=10
        ).stdout

    def commit_file(self, filename, content):

        # Create or update a file
        file_path = self.repo_path / filename
        file_path.write_text(content, encoding="utf-8")

        # Stage the file
        self.run_git(["add", "--", filename])

        # Create a test commit
        self.run_git([
            "commit", "--no-gpg-sign",
            "-m", "Test commit"
        ])

    def test_valid_repository(self):

        # Initialize the engine using a valid repository
        engine = GitDiffAnalyzer(str(self.repo_path))

        # Verify the repository path
        self.assertEqual(
            engine.repo_path,
            self.repo_path.resolve()
        )

    def test_nonexistent_directory(self):

        # Create a path that does not exist
        invalid_path = self.repo_path / "missing"

        # Verify that the engine raises ValueError
        with self.assertRaises(ValueError):
            GitDiffAnalyzer(str(invalid_path))
    def test_invalid_repository(self):

        # Create a separate directory without Git
        with tempfile.TemporaryDirectory() as directory:

            # Verify that the engine rejects it
            with self.assertRaises(ValueError):
                GitDiffAnalyzer(directory)

    def test_changed_files(self):

        # Create the first commit
        self.commit_file("payment.py", "amount = 100\n")

        # Modify the file and create the second commit
        self.commit_file("payment.py", "amount = 200\n")

        # Initialize our Git diff engine
        engine = GitDiffAnalyzer(str(self.repo_path))

        # Verify the detected changed file
        self.assertEqual(
            engine.get_changed_files(),
            ["payment.py"]
        )

    def test_parse_standard_hunk(self):

        # Initialize the Git diff engine
        engine = GitDiffAnalyzer(str(self.repo_path))

        # Parse a standard Git hunk header
        result = engine.parse_hunk("@@ -10,3 +10,5 @@")

        # Verify all extracted values
        self.assertEqual(result, {
            "old_start": 10,
            "old_count": 3,
            "new_start": 10,
            "new_count": 5
        })

    def test_parse_single_line_hunk(self):

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Parse a header with omitted line counts
        result = engine.parse_hunk("@@ -5 +5 @@")

        # Missing counts should default to one
        self.assertEqual(result, {
            "old_start": 5,
            "old_count": 1,
            "new_start": 5,
            "new_count": 1
        })

    def test_invalid_hunk(self):

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Verify that malformed headers are rejected
        with self.assertRaises(ValueError):
            engine.parse_hunk("invalid header")

    def test_modified_lines(self):

        # Create the original file
        self.commit_file(
            "payment.py",
            "def payment():\n    return 100\n"
        )

        # Modify the second line
        self.commit_file(
            "payment.py",
            "def payment():\n    return 200\n"
        )

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Extract changed line numbers
        result = engine.get_changed_lines("payment.py")

        # Verify added and deleted lines
        self.assertEqual(result["added_lines"], [2])
        self.assertEqual(result["deleted_lines"], [2])

    def test_new_file(self):

        # Create the initial commit
        self.commit_file("main.py", "print('Hello')\n")

        # Create a new Python file in the second commit
        self.commit_file(
            "payment.py",
            "def payment():\n    return 100\n"
        )

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Extract changes from the newly created file
        result = engine.get_changed_lines("payment.py")

        # All lines should be added, none deleted
        self.assertEqual(result["added_lines"], [1, 2])
        self.assertEqual(result["deleted_lines"], [])

    def test_deleted_file(self):

        # Create a Python file
        self.commit_file(
            "payment.py",
            "def payment():\n    return 100\n"
        )

        # Remove the file using Git
        self.run_git(["rm", "payment.py"])

        # Commit the deletion
        self.run_git([
            "commit", "--no-gpg-sign",
            "-m", "Delete payment file"
        ])

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Extract changes from the deleted file
        result = engine.get_changed_lines("payment.py")

        # All original lines should be deleted
        self.assertEqual(result["added_lines"], [])
        self.assertEqual(result["deleted_lines"], [1, 2])

    def test_unchanged_file(self):

        # Create the original file
        self.commit_file("payment.py", "amount = 100\n")

        # Create another file without modifying payment.py
        self.commit_file("main.py", "print('Hello')\n")

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Analyze the unchanged file
        result = engine.get_changed_lines("payment.py")

        # No lines should be added or deleted
        self.assertEqual(result["added_lines"], [])
        self.assertEqual(result["deleted_lines"], [])

    def test_invalid_revision(self):

        # Create a valid initial commit
        self.commit_file("main.py", "print('Hello')\n")

        engine = GitDiffAnalyzer(str(self.repo_path))

        # Verify that an invalid revision raises ValueError
        with self.assertRaisesRegex(
            ValueError, "Invalid Git revision"
        ):
            engine.get_changed_files(
                "invalid_commit", "HEAD"
            )