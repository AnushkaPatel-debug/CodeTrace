from collections import deque
from pathlib import PurePosixPath

from app.services.multilanguage_repository_graph import (
    MultiLanguageRepositoryGraph
)


class RepositoryImpact:

    def __init__(self, analyzer):

        self.analyzer = analyzer

        self.old_builder = MultiLanguageRepositoryGraph(analyzer)
        self.new_builder = MultiLanguageRepositoryGraph(analyzer)

        self.old_graph = None
        self.new_graph = None

    def is_test_file(self, file_path):

        path = PurePosixPath(file_path)

        return (
            "tests" in path.parts
            or "test" in path.parts
            or path.name.startswith("test_")
            or path.name.endswith("_test.py")
            or (
                file_path.endswith(self.analyzer.JAVASCRIPT_EXTENSIONS)
                and self.old_builder.is_javascript_test(file_path)
            )
        )

    def get_production_functions(self, graph, skipped_files):

        return {
            node
            for node in graph.nodes
            if not self.is_test_file(
                graph.nodes[node]["file_path"]
            )
            and graph.nodes[node]["file_path"] not in skipped_files
        }

    # Reverse BFS algorithm
    def reverse_bfs(self, graph, changed_functions):

        distances = {}
        queue = deque()

        for function in changed_functions:

            if function in graph:

                distances[function] = 0
                queue.append(function)

        while queue:

            current = queue.popleft()

            for caller in sorted(graph.predecessors(current)):

                if caller not in distances:

                    distances[caller] = distances[current] + 1

                    queue.append(caller)

        return distances

    def merge_impact(self, old_distances, new_distances):

        combined = {}

        for distances in [old_distances, new_distances]:

            for function, distance in distances.items():

                if (
                    function not in combined
                    or distance < combined[function]
                ):

                    combined[function] = distance

        return combined

    def generate_report(self):

        python_changes = self.analyzer.get_function_changes()

        javascript_changes = (
            self.analyzer.get_javascript_function_changes()
        )

        changes = {
            key: python_changes[key] + javascript_changes[key]
            for key in ("added", "modified", "deleted", "skipped")
        }

        self.old_graph = self.old_builder.build(
            self.analyzer.base_commit
        )

        self.new_graph = self.new_builder.build(
            self.analyzer.target_commit
        )

        skipped_files = (
            set(self.old_builder.skipped_files)
            | set(self.new_builder.skipped_files)
            | {
                item["file_path"]
                for item in changes["skipped"]
            }
        )

        old_functions = self.get_production_functions(
            self.old_graph,
            skipped_files
        )

        new_functions = self.get_production_functions(
            self.new_graph,
            skipped_files
        )

        all_functions = old_functions | new_functions

        added = set(changes["added"]) & new_functions

        modified = (
            set(changes["modified"])
            & old_functions
            & new_functions
        )

        deleted = set(changes["deleted"]) & old_functions

        all_changed = added | modified | deleted

        self.old_distances = self.reverse_bfs(
            self.old_graph,
            deleted | modified
        )

        self.new_distances = self.reverse_bfs(
            self.new_graph,
            added | modified
        )

        combined = self.merge_impact(
            self.old_distances,
            self.new_distances
        )

        affected = []

        for function, distance in combined.items():

            if (
                distance > 0
                and function not in all_changed
                and function in all_functions
            ):

                affected.append({
                    "function": function,
                    "distance": distance
                })

        affected.sort(
            key=lambda item: (
                item["distance"],
                item["function"]
            )
        )

        direct_count = sum(
            1
            for item in affected
            if item["distance"] == 1
        )

        max_depth = max(
            (item["distance"] for item in affected),
            default=0
        )

        return {
            "added": sorted(added),
            "modified": sorted(modified),
            "deleted": sorted(deleted),

            "summary": {
                "total_functions": len(all_functions),
                "total_added": len(added),
                "total_modified": len(modified),
                "total_deleted": len(deleted),
                "total_changed": len(all_changed),
                "total_affected": len(affected),
                "direct_impact_count": direct_count,
                "max_propagation_depth": max_depth
            },

            "affected_functions": affected,

            "skipped_files": sorted(skipped_files)
        }