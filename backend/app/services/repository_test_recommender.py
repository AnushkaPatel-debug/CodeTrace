from collections import deque


class RepositoryTestRecommender:

    def __init__(self, impact_engine):

        self.impact_engine = impact_engine

    # Discover test functions and methods
    def discover_tests(self, graph):

        tests = set()

        for node, metadata in graph.nodes(data=True):

            file_path = metadata["file_path"]

            name = metadata["name"]

            if not self.impact_engine.is_test_file(file_path):
                continue

            language = metadata.get("language", "python")

            if language == "python" and name.startswith("test_"):

                tests.add(node)

            elif (
                language in ("javascript", "typescript")
                and metadata.get("kind") == "test_case"
            ):

                tests.add(node)

        return tests

    # Trace impacted functions called by a test
    def find_matches(
        self,
        test,
        graph,
        distances,
        relevant_functions
    ):

        if test not in distances or test not in graph:
            return set()

        matched = set()
        visited = {test}

        queue = deque([test])

        while queue:

            current = queue.popleft()

            for target in graph.successors(current):

                if target not in distances:
                    continue

                if distances[target] >= distances[current]:
                    continue

                if target in relevant_functions:

                    matched.add(target)

                elif target not in visited:

                    visited.add(target)
                    queue.append(target)

        return matched

    # Generate test recommendations
    def generate_report(self, report):

        old_graph = self.impact_engine.old_graph
        new_graph = self.impact_engine.new_graph

        old_tests = self.discover_tests(old_graph)
        new_tests = self.discover_tests(new_graph)

        skipped_files = set(report["skipped_files"])

        new_tests = {
            test for test in new_tests
            if new_graph.nodes[test]["file_path"]
            not in skipped_files
        }

        changed = set(
            report["added"]
            + report["modified"]
            + report["deleted"]
        )

        impacted = {
            item["function"]: item["distance"]
            for item in report["affected_functions"]
        }

        relevant_functions = changed | set(impacted)

        function_changes = (
            self.impact_engine.analyzer.get_function_changes()
        )

        changed_tests = set(
            function_changes["added"]
            + function_changes["modified"]
        )

        for test in old_tests & new_tests:

            old_metadata = old_graph.nodes[test]
            new_metadata = new_graph.nodes[test]

            if new_metadata.get("kind") != "test_case":
                continue

            if (
                old_metadata.get("fingerprint")
                != new_metadata.get("fingerprint")
            ):

                changed_tests.add(test)

        recommendations = []

        for test in sorted(new_tests):

            old_matches = self.find_matches(
                test,
                old_graph,
                self.impact_engine.old_distances,
                relevant_functions
            )

            new_matches = self.find_matches(
                test,
                new_graph,
                self.impact_engine.new_distances,
                relevant_functions
            )

            matched = old_matches | new_matches

            test_changed = (
                test in changed_tests
                or test not in old_tests
            )

            if not matched and not test_changed:
                continue

            if matched & changed:

                priority = "CRITICAL"

            elif test_changed or any(
                impacted.get(function) == 1
                for function in matched
            ):

                priority = "HIGH"

            else:

                priority = "MEDIUM"

            recommendations.append({
                "test_name": test,

                "matched_functions": sorted(matched),

                "priority": priority,

                "reason": (
                    "Test added or modified"
                    if test_changed
                    else "Static dependency path"
                )
            })

        priority_order = {
            "CRITICAL": 0,
            "HIGH": 1,
            "MEDIUM": 2
        }

        recommendations.sort(
            key=lambda test: (
                priority_order[test["priority"]],
                test["test_name"]
            )
        )

        total_tests = len(new_tests)

        recommended_tests = len(recommendations)

        other_tests = total_tests - recommended_tests

        reduction = (
            round(other_tests / total_tests * 100, 2)
            if total_tests else 0
        )

        return {
            "summary": {

                "total_tests": total_tests,

                "recommended_tests": recommended_tests,

                "other_tests": other_tests,

                "unprioritized_percentage": reduction,

"potential_test_reduction": (
    reduction if recommended_tests > 0 else 0.0
)

            },

            "recommended_tests": recommendations
        }