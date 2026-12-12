import subprocess
import re
from pathlib import Path


class GitDiffAnalyzer:

    def __init__(self, repo_path: str):

        # Convert repository path into an absolute path
        self.repo_path = Path(repo_path).resolve()

        # Check whether the directory exists
        if not self.repo_path.is_dir():
            raise ValueError("Repository directory does not exist")

        # Validate the Git repository
        self._validate_repository()

        # Resolve the root so file paths are repository-relative
        self.repo_path = Path(
            self._run_git(["rev-parse", "--show-toplevel"]).strip()
        )

    def _run_git(self, args: list[str]):

        try:
            # Execute Git inside the specified repository
            result = subprocess.run(
                ["git", "--no-pager", *args],
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True,
                timeout=10
            )

            # Return the Git command output
            return result.stdout

        except FileNotFoundError as error:

            # Handle missing Git installation
            raise RuntimeError(
                "Git executable not found"
            ) from error

        except subprocess.TimeoutExpired as error:

            # Handle Git command timeout
            raise RuntimeError(
                "Git command timed out"
            ) from error

    def _validate_repository(self):

        try:
            # Check whether the directory is inside a Git working tree
            result = self._run_git([
                "rev-parse",
                "--is-inside-work-tree"
            ])

            # Reject invalid Git working trees
            if result.strip() != "true":
                raise ValueError("Not a valid Git working tree")

        except subprocess.CalledProcessError as error:

            # Handle invalid repositories
            raise ValueError(
                "Not a valid Git repository"
            ) from error

    def _validate_revision(self, revision: str):

        try:
            # Verify revision and resolve it to a commit hash
            result = self._run_git([
                "rev-parse",
                "--verify",
                "--end-of-options",
                revision + "^{commit}"
            ])

            # Return the validated commit hash
            return result.strip()

        except subprocess.CalledProcessError as error:

            # Handle invalid commit references
            raise ValueError(
                f"Invalid Git revision: {revision}"
            ) from error

    def get_changed_files(
        self,
        base: str = "HEAD~1",
        target: str = "HEAD"
    ):

        # Validate both Git revisions
        base = self._validate_revision(base)
        target = self._validate_revision(target)

        # Extract changed file names between commits
        output = self._run_git([
            "diff",
            "--no-renames",
            "--name-only",
            "-z",
            base,
            target,
            "--"
        ])

        # Convert null-separated output into a list
        return [
            file for file in output.split("\0") if file
        ]

    def parse_hunk(self, header: str):

        # Regular expression for Git hunk headers
        pattern = r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@"

        # Match the header against the pattern
        match = re.match(pattern, header)

        # Reject invalid hunk headers
        if not match:
            raise ValueError("Invalid hunk header")

        # Extract old and new line ranges
        return {
            "old_start": int(match.group(1)),
            "old_count": int(match.group(2) or 1),
            "new_start": int(match.group(3)),
            "new_count": int(match.group(4) or 1)
        }

    def get_changed_lines(
        self,
        file_path: str,
        base: str = "HEAD~1",
        target: str = "HEAD"
    ):

        # Validate both Git revisions
        base = self._validate_revision(base)
        target = self._validate_revision(target)

        # Get Git diff without unchanged context lines
        output = self._run_git([
            "--literal-pathspecs",
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            "--no-color",
            "--unified=0",
            base,
            target,
            "--",
            file_path
        ])

        # Store added and deleted line numbers
        added_lines = []
        deleted_lines = []

        # Process every line of Git diff output
        for line in output.split("\n"):

            # Identify Git hunk headers
            if line.startswith("@@ "):

                # Extract information from the hunk header
                hunk = self.parse_hunk(line)

                # Generate deleted line numbers
                deleted_lines.extend(range(
                    hunk["old_start"],
                    hunk["old_start"] + hunk["old_count"]
                ))

                # Generate added line numbers
                added_lines.extend(range(
                    hunk["new_start"],
                    hunk["new_start"] + hunk["new_count"]
                ))

        # Return structured changed-line information
        return {
            "file_path": file_path,
            "added_lines": added_lines,
            "deleted_lines": deleted_lines
        }
    
    def get_file_content(
        self, file_path: str, revision: str = "HEAD"
    ):

        # Validate and resolve the Git revision
        commit = self._validate_revision(revision)

        # Combine commit hash and repository-relative path
        object_path = f"{commit}:{file_path}"

        # Retrieve file contents from the specified commit
        return self._run_git(["show", object_path])
    def file_exists(
        self, file_path: str, revision: str
    ):

        # Validate and resolve the Git revision
        commit = self._validate_revision(revision)

        # Retrieve all tracked file paths in the commit
        output = self._run_git([
            "ls-tree", "-r", "--name-only", "-z", commit
        ])

        # Check whether the requested file exists
        return file_path in output.split("\0")