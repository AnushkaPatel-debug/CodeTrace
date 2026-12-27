import json
import re
import requests
from contextlib import contextmanager
from app.services.github_repository import fetched_repository
from app.services.github_repository import (
    RepositoryError,
    normalize_github_url
)


MAX_RESPONSE_BYTES = 6 * 1024 * 1024


# Validate pull request URLs

def parse_pull_request_url(url):

    pattern = (
        r"https://github\.com/"
        r"([A-Za-z0-9][A-Za-z0-9-]{0,38})/"
        r"([A-Za-z0-9_.-]{1,100})/"
        r"pull/([1-9][0-9]{0,9})/?"
    )

    match = re.fullmatch(pattern, url.strip())

    if not match:
        raise RepositoryError(
            "Enter a valid GitHub pull request URL."
        )

    owner, repo, number = match.groups()

    repository_url = normalize_github_url(
        f"{owner}/{repo}"
    ).removesuffix(".git")

    owner, repo = repository_url.removeprefix(
        "https://github.com/"
    ).split("/")

    return owner, repo, int(number)


# Validate immutable commit identifiers

def validate_sha(value):

    if (
        not isinstance(value, str)
        or not re.fullmatch(r"[a-fA-F0-9]{40}", value)
    ):
        raise RepositoryError("Invalid commit identifier.")

    return value.lower()


# Retrieve bounded GitHub API responses

def get_github_json(url, params=None):

    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CodeTrace"
    }

    try:

        with requests.Session() as session:

            session.trust_env = False

            with session.get(
                url,
                params=params,
                headers=headers,
                timeout=(5, 20),
                allow_redirects=False,
                stream=True
            ) as response:

                if response.status_code == 404:
                    raise RepositoryError(
                        "GitHub resource not found or inaccessible."
                    )

                if response.status_code in (403, 429):
                    raise RepositoryError(
                        "GitHub API access or rate limit reached."
                    )

                if response.status_code != 200:
                    raise RepositoryError(
                        "GitHub API request failed."
                    )

                content = bytearray()

                for chunk in response.iter_content(65536):

                    content.extend(chunk)

                    if len(content) > MAX_RESPONSE_BYTES:
                        raise RepositoryError(
                            "GitHub API response is too large."
                        )

                data = json.loads(content)

                if not isinstance(data, dict):
                    raise RepositoryError(
                        "Unexpected GitHub response."
                    )

                return data

    except requests.RequestException as error:

        raise RepositoryError(
            "Unable to connect to GitHub."
        ) from error

    except (json.JSONDecodeError, UnicodeDecodeError) as error:

        raise RepositoryError(
            "Invalid GitHub API response."
        ) from error


# Resolve pull request metadata and comparison commits

def resolve_pull_request(url):

    owner, repo, number = parse_pull_request_url(url)

    api_root = (
        f"https://api.github.com/repos/{owner}/{repo}"
    )

    data = get_github_json(
        f"{api_root}/pulls/{number}"
    )

    try:

        base = data["base"]
        head = data["head"]

        if base["repo"]["private"]:
            raise RepositoryError(
                "Only public repositories are supported."
            )

        head_repo = head.get("repo")

        if head_repo and head_repo.get("private"):
            raise RepositoryError(
                "Private pull request sources are unsupported."
            )

        base_sha = validate_sha(base["sha"])
        head_sha = validate_sha(head["sha"])

        # Resolve merge base to exclude unrelated base changes

        comparison = get_github_json(
            f"{api_root}/compare/{base_sha}...{head_sha}",
            params={"per_page": 1}
        )

        merge_base = validate_sha(
            comparison["merge_base_commit"]["sha"]
        )

        return {
            "repository_url": (
                f"https://github.com/{owner}/{repo}"
            ),

            "pull_request_url": (
                f"https://github.com/{owner}/{repo}/pull/{number}"
            ),

            "number": number,
            "title": data["title"],
            "state": data["state"],

            "base_branch": base["ref"],
            "head_branch": head["ref"],

            "base_branch_commit": base_sha,
            "base_commit": merge_base,
            "target_commit": head_sha,

            "target_ref": f"refs/pull/{number}/head"
        }

    except (KeyError, TypeError) as error:

        raise RepositoryError(
            "Incomplete pull request metadata."
        ) from error
    

    

@contextmanager
def fetched_pull_request(url):

    metadata = resolve_pull_request(url)

    with fetched_repository(
        metadata["repository_url"],
        base=metadata["base_commit"],
        target=metadata["target_ref"]
    ) as repo:

        if (
            repo["base_commit"] != metadata["base_commit"]
            or repo["target_commit"] != metadata["target_commit"]
        ):
            raise RepositoryError(
                "Pull request changed during analysis. "
                "Please try again."
            )

        yield {
            **repo,
            "pull_request": metadata
        }