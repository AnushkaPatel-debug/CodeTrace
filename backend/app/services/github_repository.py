import os
import re
import subprocess
import tempfile

from contextlib import contextmanager


class RepositoryError(ValueError):
    pass


# Validate public GitHub repository URLs
def normalize_github_url(url):

    pattern = (
        r"(?:https://github\.com/)?"
        r"([A-Za-z0-9][A-Za-z0-9-]{0,38})/"
        r"([A-Za-z0-9_.-]{1,100})/?"
    )

    match = re.fullmatch(pattern, url.strip())

    if not match:
        raise RepositoryError(
            "Enter a valid public GitHub repository URL."
        )

    owner, repo = match.groups()

    repo = repo.removesuffix(".git")

    if not repo or repo in (".", "..") or repo.startswith("-"):
        raise RepositoryError("Invalid repository name.")

    return f"https://github.com/{owner}/{repo}.git"


# Validate branch, tag or commit reference
def validate_revision(revision):

    revision = revision.strip()

    if revision == "HEAD":
        return revision

    if re.fullmatch(r"[a-fA-F0-9]{40}", revision):
        return revision

    if not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9._/-]{0,199}",
        revision
    ):
        raise RepositoryError("Invalid Git revision.")

    if (
        ".." in revision
        or "//" in revision
        or revision.endswith(("/", ".", ".lock"))
    ):
        raise RepositoryError("Invalid Git revision.")

    if revision.startswith("refs/"):

        if not revision.startswith(
            ("refs/heads/", "refs/tags/")
        ):
            raise RepositoryError("Unsupported Git reference.")

        return revision

    return f"refs/heads/{revision}"


# Execute Git commands safely
def run_git(repo_path, arguments, timeout=30, raw=False):
    allowed_env = {
        "PATH", "HOME", "LANG", "LC_ALL",
        "SSL_CERT_FILE", "SSL_CERT_DIR",
        "HTTPS_PROXY", "HTTP_PROXY", "NO_PROXY"
    }

    env = {
        key: value
        for key, value in os.environ.items()
        if key in allowed_env
    }

    env.update({
        "GIT_TERMINAL_PROMPT": "0",
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ASKPASS": "/bin/false",
    })

    try:
        result = subprocess.run(
            [
                "git",
                "--no-pager",
                "-C",
                repo_path,
                *arguments
            ],
            capture_output=True,
            text=not raw,
            check=True,
            timeout=timeout,
            env=env
        )

        return result.stdout if raw else result.stdout.strip()

    except subprocess.TimeoutExpired as error:
        raise RepositoryError(
            "Git operation timed out."
        ) from error

    except subprocess.CalledProcessError as error:
        raise RepositoryError(
            "Git operation failed. Check repository and revisions."
        ) from error

    except FileNotFoundError as error:
        raise RepositoryError(
            "Git is not installed."
        ) from error


# Retrieve selected revision from GitHub
def fetch_revision(repo_path, url, revision, destination, depth):

    run_git(
        repo_path,
        [
            "-c", "protocol.allow=never",
            "-c", "protocol.https.allow=always",
            "-c", "http.followRedirects=false",
            "-c", "http.sslVerify=true",
            "-c", "credential.helper=",
            "fetch",
            "--no-tags",
            "--no-recurse-submodules",
            f"--depth={depth}",
            url,
            f"+{revision}:{destination}"
        ],
        timeout=60
    )


# Create an isolated temporary Git repository
@contextmanager
def fetched_repository(
    repository_url,
    base="HEAD~1",
    target="HEAD"
):

    url = normalize_github_url(repository_url)

    target_ref = validate_revision(target)

    base_ref = (
        None
        if base.strip() == "HEAD~1"
        else validate_revision(base)
    )

    with tempfile.TemporaryDirectory(
        prefix="codetrace-"
    ) as repo_path:

        # Initialize a bare Git repository
        run_git(repo_path, ["init", "--bare", "--quiet"])

        # Fetch target revision
        fetch_revision(
            repo_path,
            url,
            target_ref,
            "refs/codetrace/target",
            2 if base_ref is None else 1
        )

        # Resolve target to immutable commit SHA
        target_sha = run_git(
            repo_path,
            [
                "rev-parse",
                "--verify",
                "refs/codetrace/target^{commit}"
            ]
        )

        if base_ref is None:

            # First parent of selected target commit
            base_sha = run_git(
                repo_path,
                [
                    "rev-parse",
                    "--verify",
                    f"{target_sha}^1"
                ]
            )

        else:

            fetch_revision(
                repo_path,
                url,
                base_ref,
                "refs/codetrace/base",
                1
            )

            base_sha = run_git(
                repo_path,
                [
                    "rev-parse",
                    "--verify",
                    "refs/codetrace/base^{commit}"
                ]
            )

        yield {
            "repo_path": repo_path,
            "repository_url": url.removesuffix(".git"),
            "base_commit": base_sha,
            "target_commit": target_sha
        }