import os
import re
import time
import signal
import selectors
import subprocess
import tempfile

from contextlib import contextmanager


MAX_REPOSITORY_BYTES = 128 * 1024 * 1024
MAX_OUTPUT_BYTES = 8 * 1024 * 1024
MAX_ERROR_BYTES = 1024 * 1024

FETCH_TIMEOUT = 60
SIZE_CHECK_INTERVAL = 0.2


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


# Validate branch, tag, commit or PR reference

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

    if re.fullmatch(
        r"refs/pull/[1-9][0-9]{0,9}/head",
        revision
    ):
        return revision

    if revision.startswith("refs/"):

        if not revision.startswith(
            ("refs/heads/", "refs/tags/")
        ):
            raise RepositoryError(
                "Unsupported Git reference."
            )

        return revision

    return f"refs/heads/{revision}"


# Monitor repository disk usage

def repository_size_exceeds(repo_path, limit):

    total = 0

    for directory, _, files in os.walk(
        repo_path,
        followlinks=False
    ):

        for filename in files:

            path = os.path.join(directory, filename)

            try:

                info = os.stat(
                    path,
                    follow_symlinks=False
                )

            except FileNotFoundError:

                # Git may rename temporary pack files

                continue

            total += info.st_size

            if total > limit:
                return True

    return False


# Terminate Git and its child processes

def terminate_git(process):

    try:

        os.killpg(process.pid, signal.SIGKILL)

    except ProcessLookupError:

        pass

    except OSError:

        if process.poll() is None:

            try:
                process.kill()
            except ProcessLookupError:
                pass

    try:

        process.wait(timeout=3)

    except subprocess.TimeoutExpired:

        pass


# Execute Git with bounded output and time

def run_git(
    repo_path,
    arguments,
    timeout=30,
    raw=False,
    max_repo_bytes=None
):

    inside_worker = (
        os.getenv("CODETRACE_ANALYSIS_WORKER") == "1"
        and os.getpid() == os.getpgrp()
    )

    allowed_env = {
        "PATH",
        "HOME",
        "LANG",
        "LC_ALL",
        "SSL_CERT_FILE",
        "SSL_CERT_DIR",
        "HTTPS_PROXY",
        "HTTP_PROXY",
        "NO_PROXY"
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

        process = subprocess.Popen(
            [
                "git",
                "--no-pager",
                "-C",
                str(repo_path),

                "-c", "gc.auto=0",
                "-c", "maintenance.auto=false",

                *arguments
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=not inside_worker,
            env=env
        )

    except FileNotFoundError as error:

        raise RepositoryError(
            "Git is not installed."
        ) from error

    except OSError as error:

        raise RepositoryError(
            "Unable to start Git."
        ) from error

    stdout = bytearray()
    stderr_size = 0

    deadline = time.monotonic() + timeout

    next_size_check = 0

    finished = False

    try:

        with selectors.DefaultSelector() as selector:

            selector.register(
                process.stdout,
                selectors.EVENT_READ,
                "stdout"
            )

            selector.register(
                process.stderr,
                selectors.EVENT_READ,
                "stderr"
            )

            while (
                selector.get_map()
                or process.poll() is None
            ):

                now = time.monotonic()

                if now >= deadline:

                    raise RepositoryError(
                        "Git operation timed out."
                    )

                # Monitor total temporary repository size

                if (
                    max_repo_bytes is not None
                    and now >= next_size_check
                ):

                    if repository_size_exceeds(
                        repo_path,
                        max_repo_bytes
                    ):

                        raise RepositoryError(
                            "Repository exceeds the "
                            "128 MiB analysis limit."
                        )

                    next_size_check = (
                        now + SIZE_CHECK_INTERVAL
                    )

                wait_time = min(
                    0.2,
                    max(0, deadline - time.monotonic())
                )

                if not selector.get_map():

                    try:

                        process.wait(
                            timeout=min(wait_time, 0.02)
                        )

                    except subprocess.TimeoutExpired:

                        pass

                    continue

                events = selector.select(
                    timeout=wait_time
                )

                for key, _ in events:

                    chunk = os.read(
                        key.fileobj.fileno(),
                        65536
                    )

                    if not chunk:

                        selector.unregister(
                            key.fileobj
                        )

                        continue

                    if key.data == "stdout":

                        if (
                            len(stdout) + len(chunk)
                            > MAX_OUTPUT_BYTES
                        ):

                            raise RepositoryError(
                                "Git output exceeds "
                                "the analysis limit."
                            )

                        stdout.extend(chunk)

                    else:

                        stderr_size += len(chunk)

                        if stderr_size > MAX_ERROR_BYTES:

                            raise RepositoryError(
                                "Git error output exceeds "
                                "the analysis limit."
                            )

        process.wait()

        finished = True

        # Final repository size verification

        if (
            max_repo_bytes is not None
            and repository_size_exceeds(
                repo_path,
                max_repo_bytes
            )
        ):

            raise RepositoryError(
                "Repository exceeds the "
                "128 MiB analysis limit."
            )

        if process.returncode != 0:

            raise RepositoryError(
                "Git operation failed. "
                "Check repository and revisions."
            )

        result = bytes(stdout)

        if raw:
            return result

        return result.decode("utf-8").strip()

    except UnicodeDecodeError as error:

        raise RepositoryError(
            "Unsupported Git output encoding."
        ) from error

    except OSError as error:

        raise RepositoryError(
            "Git input/output operation failed."
        ) from error

    finally:

        if not finished:

            if inside_worker:
                os.killpg(os.getpgrp(), signal.SIGKILL)
            else:
                terminate_git(process)

        process.stdout.close()
        process.stderr.close()


# Retrieve selected revision

def fetch_revision(
    repo_path,
    url,
    revision,
    destination,
    depth
):

    run_git(
        repo_path,
        [
            "-c", "protocol.allow=never",
            "-c", "protocol.https.allow=always",
            "-c", "http.followRedirects=false",
            "-c", "http.sslVerify=true",
            "-c", "credential.helper=",

            "-c", "fetch.fsckObjects=true",
            "-c", "fetch.unpackLimit=1",

            "fetch",
            "--no-tags",
            "--no-recurse-submodules",

            f"--depth={depth}",

            url,

            f"+{revision}:{destination}"
        ],
        timeout=FETCH_TIMEOUT,
        max_repo_bytes=MAX_REPOSITORY_BYTES
    )


# Create an isolated bare repository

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

        # Disable Git templates

        run_git(
            repo_path,
            [
                "init",
                "--bare",
                "--quiet",
                "--template="
            ]
        )

        # Fetch target revision

        fetch_revision(
            repo_path,
            url,
            target_ref,
            "refs/codetrace/target",
            2 if base_ref is None else 1
        )

        target_sha = run_git(
            repo_path,
            [
                "rev-parse",
                "--verify",
                "refs/codetrace/target^{commit}"
            ]
        )

        if base_ref is None:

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