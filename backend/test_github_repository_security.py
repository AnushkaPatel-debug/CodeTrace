import tempfile
import unittest

from pathlib import Path
from unittest.mock import patch

from app.services.github_repository import (
    RepositoryError,
    normalize_github_url,
    validate_revision,
    fetched_repository,
    run_git
)


class TestGitHubRepositorySecurity(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.temp_dir = tempfile.TemporaryDirectory()

        cls.addClassCleanup(cls.temp_dir.cleanup)

        root = Path(cls.temp_dir.name)

        cls.repo_path = root / "repository"
        cls.repo_path.mkdir()

        run_git(
            str(cls.repo_path),
            ["init", "--bare", "--quiet", "--template="]
        )

        # Create controlled text and binary Git objects

        text_file = root / "sample.txt"
        text_file.write_bytes(b"A" * 200)

        binary_file = root / "binary.dat"
        cls.binary_data = b"\x00\xff\x01\xfe"

        binary_file.write_bytes(cls.binary_data)

        cls.text_object = run_git(
            str(cls.repo_path),
            ["hash-object", "-w", str(text_file)]
        )

        cls.binary_object = run_git(
            str(cls.repo_path),
            ["hash-object", "-w", str(binary_file)]
        )

    # Test 1: Valid repository URL

    def test_valid_repository_url(self):

        self.assertEqual(
            normalize_github_url("example/project"),
            "https://github.com/example/project.git"
        )

    # Test 2: Unsafe repository URLs

    def test_invalid_repository_urls(self):

        urls = [
            "https://example.com/test/project",
            "http://github.com/test/project",
            "file:///etc/passwd",
            "git@github.com:test/project.git",
            "https://github.com@evil.com/test/project"
        ]

        for url in urls:

            with self.subTest(url=url):

                with self.assertRaises(RepositoryError):

                    normalize_github_url(url)

    # Test 3: Unsafe Git revisions

    def test_invalid_revisions(self):

        revisions = [
            "--upload-pack",
            "../main",
            "main..other",
            "refs/pull/10/merge",
            "branch@{1}"
        ]

        for revision in revisions:

            with self.subTest(revision=revision):

                with self.assertRaises(RepositoryError):

                    validate_revision(revision)

    # Test 4: Binary output preservation

    def test_raw_binary_output(self):

        result = run_git(
            str(self.repo_path),
            ["cat-file", "blob", self.binary_object],
            raw=True
        )

        self.assertEqual(result, self.binary_data)

    # Test 5: Invalid text encoding

    def test_invalid_text_encoding(self):

        with self.assertRaisesRegex(
            RepositoryError,
            "Unsupported Git output encoding"
        ):

            run_git(
                str(self.repo_path),
                ["cat-file", "blob", self.binary_object]
            )

    # Test 6: Excessive command output

    @patch(
        "app.services.github_repository.MAX_OUTPUT_BYTES",
        32
    )
    def test_output_limit(self):

        with self.assertRaisesRegex(
            RepositoryError,
            "Git output exceeds"
        ):

            run_git(
                str(self.repo_path),
                ["cat-file", "blob", self.text_object]
            )

    # Test 7: Excessive error output

    @patch(
        "app.services.github_repository.MAX_ERROR_BYTES",
        8
    )
    def test_error_output_limit(self):

        with self.assertRaisesRegex(
            RepositoryError,
            "Git error output exceeds"
        ):

            run_git(
                str(self.repo_path),
                ["not-a-codetrace-command"]
            )

    # Test 8: Git command timeout

    def test_timeout(self):

        # Controlled test command, not repository-provided code

        with self.assertRaisesRegex(
            RepositoryError,
            "Git operation timed out"
        ):

            run_git(
                str(self.repo_path),
                [
                    "-c",
                    "alias.codetrace-wait=!sleep 3",
                    "codetrace-wait"
                ],
                timeout=0.1
            )

    # Test 9: Repository size limit

    def test_repository_size_limit(self):

        with self.assertRaisesRegex(
            RepositoryError,
            "Repository exceeds"
        ):

            run_git(
                str(self.repo_path),
                ["rev-parse", "--is-bare-repository"],
                max_repo_bytes=1
            )

    # Test 10: Cleanup after a failed fetch

    def test_cleanup_after_failure(self):

        created_paths = []

        def failed_fetch(repo_path, *args, **kwargs):

            created_paths.append(Path(repo_path))

            raise RepositoryError(
                "Simulated fetch failure"
            )

        with patch(
            "app.services.github_repository.fetch_revision",
            side_effect=failed_fetch
        ):

            with self.assertRaises(RepositoryError):

                with fetched_repository("example/project"):
                    pass

        self.assertEqual(len(created_paths), 1)

        self.assertFalse(created_paths[0].exists())


if __name__ == "__main__":
    unittest.main()