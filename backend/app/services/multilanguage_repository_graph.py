from pathlib import PurePosixPath

from app.services.repository_graph import RepositoryGraph
from app.services.javascript_repository_graph import (
    JavaScriptRepositoryGraph
)


class MultiLanguageRepositoryGraph(RepositoryGraph):

    def __init__(self, analyzer):

        super().__init__(analyzer)

        self.javascript_builder = JavaScriptRepositoryGraph(
            analyzer
        )

    # Identify JavaScript test files
    @staticmethod
    def is_javascript_test(file_path):

        path = PurePosixPath(file_path)

        return (
            any(
                part in (
                    "test",
                    "tests",
                    "__tests__",
                    "__mocks__"
                )
                for part in path.parts
            )
            or path.stem.endswith((".test", ".spec"))
            or path.name.startswith("test_")
        )

    # Combine Python and JavaScript dependency graphs
    def build(self, revision):

        python_graph = super().build(revision)

        for node in python_graph.nodes:

            python_graph.nodes[node]["language"] = "python"

        javascript_graph = self.javascript_builder.build(
            revision
        )

        python_graph.update(javascript_graph)

        self.unresolved_calls.extend(
            self.javascript_builder.unresolved_calls
        )

        for item in self.javascript_builder.skipped_files:

            file_path = item["file_path"]

            if isinstance(self.skipped_files, set):

                self.skipped_files.add(file_path)

            elif file_path not in self.skipped_files:

                self.skipped_files.append(file_path)

        return self.graph