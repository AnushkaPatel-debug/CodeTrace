import unittest

from contextlib import nullcontext
from unittest.mock import patch

from pydantic import ValidationError

from app.api.repository import RepositoryRequest

from app.services.github_repository import (
    RepositoryError,
    validate_revision
)

from app.services.github_pull_request import (
    parse_pull_request_url,
    resolve_pull_request,
    fetched_pull_request,
    validate_sha
)


class TestGitHubPullRequest(unittest.TestCase):

    def setUp(self):

        self.url = "https://github.com/example/project/pull/10"

        self.base_branch_sha = "a" * 40
        self.head_sha = "b" * 40
        self.merge_base_sha = "c" * 40

        self.metadata = {
            "title": "Update helper function",
            "state": "open",

            "base": {
                "sha": self.base_branch_sha,
                "ref": "main",
                "repo": {"private": False}
            },

            "head": {
                "sha": self.head_sha,
                "ref": "feature-branch",
                "repo": {"private": False}
            }
        }

        self.resolved = {
            "repository_url": "https://github.com/example/project",
            "pull_request_url": self.url,
            "number": 10,
            "base_commit": self.merge_base_sha,
            "target_commit": self.head_sha,
            "target_ref": "refs/pull/10/head"
        }

    # Test 1: Valid PR URL

    def test_valid_url(self):

        self.assertEqual(
            parse_pull_request_url(self.url),
            ("example", "project", 10)
        )

    # Test 2: Invalid PR URLs

    def test_invalid_urls(self):

        urls = [
            "https://example.com/project/pull/10",
            "http://github.com/example/project/pull/10",
            "https://github.com/example/project/issues/10",
            "https://github.com/example/project/pull/0",
            "https://github.com/example/project/pull/abc"
        ]

        for url in urls:

            with self.subTest(url=url):

                with self.assertRaises(RepositoryError):

                    parse_pull_request_url(url)

    # Test 3: Correct merge base selection

    @patch(
        "app.services.github_pull_request.get_github_json"
    )
    def test_merge_base_resolution(self, mock_api):

        mock_api.side_effect = [
            self.metadata,
            {
                "merge_base_commit": {
                    "sha": self.merge_base_sha
                }
            }
        ]

        result = resolve_pull_request(self.url)

        self.assertEqual(
            result["base_commit"],
            self.merge_base_sha
        )

        self.assertEqual(
            result["target_commit"],
            self.head_sha
        )

        self.assertNotEqual(
            result["base_commit"],
            self.base_branch_sha
        )

    # Test 4: Private repositories are rejected

    @patch(
        "app.services.github_pull_request.get_github_json"
    )
    def test_private_repository(self, mock_api):

        self.metadata["base"]["repo"]["private"] = True

        mock_api.return_value = self.metadata

        with self.assertRaises(RepositoryError):

            resolve_pull_request(self.url)

    # Test 5: Invalid commit SHA

    def test_invalid_sha(self):

        with self.assertRaises(RepositoryError):

            validate_sha("invalid-commit")

    # Test 6: Allowed PR references

    def test_pull_request_reference(self):

        self.assertEqual(
            validate_revision("refs/pull/10/head"),
            "refs/pull/10/head"
        )

        with self.assertRaises(RepositoryError):

            validate_revision("refs/pull/10/merge")

    # Test 7: Successful PR fetching

    @patch(
        "app.services.github_pull_request.fetched_repository"
    )
    @patch(
        "app.services.github_pull_request.resolve_pull_request"
    )
    def test_fetch_pull_request(
        self,
        mock_resolve,
        mock_fetch
    ):

        mock_resolve.return_value = self.resolved

        mock_fetch.return_value = nullcontext({
            "repo_path": "/tmp/test",
            "base_commit": self.merge_base_sha,
            "target_commit": self.head_sha
        })

        with fetched_pull_request(self.url) as result:

            self.assertEqual(
                result["pull_request"]["number"],
                10
            )

    # Test 8: PR changes during fetching

    @patch(
        "app.services.github_pull_request.fetched_repository"
    )
    @patch(
        "app.services.github_pull_request.resolve_pull_request"
    )
    def test_changed_pull_request(
        self,
        mock_resolve,
        mock_fetch
    ):

        mock_resolve.return_value = self.resolved

        mock_fetch.return_value = nullcontext({
            "repo_path": "/tmp/test",
            "base_commit": self.merge_base_sha,
            "target_commit": "d" * 40
        })

        with self.assertRaises(RepositoryError):

            with fetched_pull_request(self.url):
                pass

    # Test 9: Valid analysis requests

    def test_valid_analysis_modes(self):

        repository = RepositoryRequest(
            repository_url="https://github.com/example/project"
        )

        pull_request = RepositoryRequest(
            pull_request_url=self.url
        )

        self.assertEqual(repository.target, "HEAD")

        self.assertEqual(
            pull_request.pull_request_url,
            self.url
        )

    # Test 10: Invalid analysis requests

    def test_invalid_analysis_modes(self):

        with self.assertRaises(ValidationError):

            RepositoryRequest()

        with self.assertRaises(ValidationError):

            RepositoryRequest(
                repository_url="https://github.com/example/project",
                pull_request_url=self.url
            )

        with self.assertRaises(ValidationError):

            RepositoryRequest(
                pull_request_url=self.url,
                target="another-branch"
            )


if __name__ == "__main__":
    unittest.main()