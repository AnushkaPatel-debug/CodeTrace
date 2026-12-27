import tempfile
import unittest
import subprocess

from pathlib import Path

from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_graph import RepositoryGraph


class TestRepositoryGraphResolution(unittest.TestCase):

    @classmethod
    def git(cls, *args):

        return subprocess.run(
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
        ).stdout.strip()

    @classmethod
    def setUpClass(cls):

        cls.temp_dir = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp_dir.cleanup)

        cls.repo_path = Path(cls.temp_dir.name)

        cls.git("init", "--quiet")
        cls.git("config", "user.name", "CodeTrace Test")
        cls.git("config", "user.email", "test@example.com")

        (cls.repo_path / "helpers.py").write_text(
            """
class Worker:

    def run(self):
        return 1


class OtherWorker:

    def run(self):
        return 2
""",
            encoding="utf-8"
        )

        (cls.repo_path / "service.py").write_text(
            """
from helpers import Worker, OtherWorker


def chained():
    return Worker().run()


def ambiguous():
    worker = Worker()
    worker = OtherWorker()
    return worker.run()


class Service:

    def __init__(self):
        self.worker = Worker()

    def process(self):
        return self.worker.run()
""",
            encoding="utf-8"
        )

        (cls.repo_path / "test_example.py").write_text(
            """
import unittest

from helpers import Worker, OtherWorker


class TestWorker(unittest.TestCase):

    def setUp(self):
        self.engine = Worker()

    def test_calls(self):
        self.engine.run()


class TestAmbiguous(unittest.TestCase):

    def setUp(self):
        self.engine = Worker()
        self.engine = OtherWorker()

    def test_calls(self):
        self.engine.run()
""",
            encoding="utf-8"
        )

        cls.git("add", ".")
        cls.git("commit", "-m", "Dependency test fixture")

        commit = cls.git("rev-parse", "HEAD")

        analyzer = RepositoryAnalyzer(
            str(cls.repo_path),
            commit,
            commit
        )

        cls.builder = RepositoryGraph(analyzer)

        cls.graph = cls.builder.build(commit)

    def test_setup_instance_resolution(self):

        self.assertTrue(
            self.graph.has_edge(
                "test_example.py::TestWorker.test_calls",
                "helpers.py::Worker.run"
            )
        )

    def test_chained_constructor_resolution(self):

        self.assertTrue(
            self.graph.has_edge(
                "service.py::chained",
                "helpers.py::Worker.run"
            )
        )

    def test_constructor_attribute_resolution(self):

        self.assertTrue(
            self.graph.has_edge(
                "service.py::Service.process",
                "helpers.py::Worker.run"
            )
        )

    def test_ambiguous_setup_not_resolved(self):

        caller = "test_example.py::TestAmbiguous.test_calls"

        self.assertFalse(
            self.graph.has_edge(
                caller,
                "helpers.py::Worker.run"
            )
        )

        self.assertFalse(
            self.graph.has_edge(
                caller,
                "helpers.py::OtherWorker.run"
            )
        )

    def test_ambiguous_local_not_resolved(self):

        caller = "service.py::ambiguous"

        self.assertFalse(
            self.graph.has_edge(
                caller,
                "helpers.py::Worker.run"
            )
        )

        self.assertFalse(
            self.graph.has_edge(
                caller,
                "helpers.py::OtherWorker.run"
            )
        )


if __name__ == "__main__":
    unittest.main()