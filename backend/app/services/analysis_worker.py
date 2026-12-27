import json
import os
import signal
import subprocess
import sys
import tempfile

from pathlib import Path

from app.services.github_repository import RepositoryError


MAX_RESULT_BYTES = 4 * 1024 * 1024 + 4096

WORKER_TIMEOUT = 110


def apply_resource_limits():

    import resource

    limits = [
        (resource.RLIMIT_AS, 320 * 1024 * 1024),
        (resource.RLIMIT_CPU, 30),
        (resource.RLIMIT_FSIZE, 128 * 1024 * 1024),
        (resource.RLIMIT_NOFILE, 128),
        (resource.RLIMIT_CORE, 0)
    ]

    for resource_type, limit in limits:

        _, hard = resource.getrlimit(resource_type)

        if hard != resource.RLIM_INFINITY:
            limit = min(limit, hard)

        resource.setrlimit(
            resource_type,
            (limit, limit)
        )


def worker_main(result_path):

    apply_resource_limits()

    from app.services.github_repository import fetched_repository
    from app.services.github_pull_request import fetched_pull_request
    from app.services.repository_analysis import RepositoryAnalyzer
    from app.services.repository_report import RepositoryReport

    try:

        payload = json.loads(
            sys.stdin.buffer.read(16384)
        )

        if payload.get("pull_request_url"):

            context = fetched_pull_request(
                payload["pull_request_url"]
            )

            mode = "pull_request"

        else:

            context = fetched_repository(
                payload["repository_url"],
                payload["base"],
                payload["target"]
            )

            mode = "repository"

        with context as repo:

            analyzer = RepositoryAnalyzer(
                repo["repo_path"],
                repo["base_commit"],
                repo["target_commit"]
            )

            report = RepositoryReport(
                analyzer,
                repo["repository_url"]
            ).generate_report()

            report["analysis_mode"] = mode

            if mode == "pull_request":
                report["pull_request"] = repo["pull_request"]

        result = {"report": report}

    except RepositoryError as error:

        result = {"error": str(error)}

    encoded = json.dumps(
        result,
        separators=(",", ":"),
        allow_nan=False
    ).encode("utf-8")

    if len(encoded) > MAX_RESULT_BYTES:

        encoded = json.dumps({
            "error": "Analysis report exceeds the size limit."
        }).encode("utf-8")

    Path(result_path).write_bytes(encoded)


def run_analysis_worker(payload):

    if sys.platform != "linux":

        raise RepositoryError(
            "Public analysis worker requires Linux."
        )

    with tempfile.TemporaryDirectory(
        prefix="codetrace-worker-"
    ) as directory:

        result_path = Path(directory) / "result.json"

        allowed = {
            "PATH",
            "LANG",
            "LC_ALL",
            "SSL_CERT_FILE",
            "SSL_CERT_DIR"
        }

        env = {
            key: value
            for key, value in os.environ.items()
            if key in allowed
        }

        env.update({
            "HOME": directory,
            "TMPDIR": directory,
            "PUBLIC_MODE": "false",
            "CODETRACE_ANALYSIS_WORKER": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1"
        })

        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "app.services.analysis_worker",
                str(result_path)
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
            cwd=str(Path(__file__).resolve().parents[2]),
            env=env
        )

        try:

            process.communicate(
                input=json.dumps(payload).encode("utf-8"),
                timeout=WORKER_TIMEOUT
            )

        except subprocess.TimeoutExpired as error:

            raise RepositoryError(
                "Analysis exceeded the allowed time."
            ) from error

        finally:

            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

            process.wait()

        if process.returncode != 0 or not result_path.exists():

            raise RepositoryError(
                "Analysis worker failed or exceeded resource limits."
            )

        with result_path.open("rb") as file:

            result = file.read(MAX_RESULT_BYTES + 1)

        if len(result) > MAX_RESULT_BYTES:

            raise RepositoryError(
                "Analysis output exceeds the size limit."
            )

        result = json.loads(result)

        if "error" in result:

            raise RepositoryError(result["error"])

        return result["report"]


if __name__ == "__main__":

    worker_main(sys.argv[1])