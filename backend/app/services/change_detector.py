from app.services.dependency_graph import DependencyGraph
from app.services.git_diff import GitDiffAnalyzer
from app.services.impact_analyzer import ImpactAnalyzer
from app.services.risk_analyzer import RiskAnalyzer
from app.services.test_recommender import TestRecommender
from app.services.ai_explainer import AIExplainer 


class ChangeDetector:

    def __init__(self, repo_path: str):

        # Initialize the existing Git diff engine
        self.git_engine = GitDiffAnalyzer(repo_path)

    def is_function_changed(
        self, start_line: int,
        end_line: int,
        changed_lines: list[int]
    ):

        # Iterate through changed lines
        for line in changed_lines:

            # Check if the line belongs to the function
            if start_line <= line <= end_line:
                return True

        return False

    def extract_functions(self, source_code: str):

        # Initialize the dependency graph engine
        engine = DependencyGraph(source_code)

        # Build the graph and extract function metadata
        engine.build()

        # Return qualified function information
        return engine.functions

    def detect_changed_functions(
        self, source_code: str,
        changed_lines: list[int]
    ):

        # Extract all functions and their boundaries
        functions = self.extract_functions(source_code)

        # Store changed function names
        changed_functions = []

        # Iterate through each function
        for name, metadata in functions.items():

            # Check if the function contains changed lines
            if self.is_function_changed(
                metadata["start_line"],
                metadata["end_line"],
                changed_lines
            ):
                changed_functions.append(name)

        # Return all detected changed functions
        return changed_functions

    def classify_changes(
        self, old_source: str, new_source: str,
        added_lines: list[int], deleted_lines: list[int]
    ):

        # Extract function names from both versions
        old = set(self.extract_functions(old_source))
        new = set(self.extract_functions(new_source))

        # Identify newly added functions
        added = new - old

        # Identify deleted functions
        deleted = old - new

        # Identify functions present in both versions
        common = old & new

        # Detect functions containing deleted lines
        old_changed = set(self.detect_changed_functions(
            old_source, deleted_lines
        ))

        # Detect functions containing added lines
        new_changed = set(self.detect_changed_functions(
            new_source, added_lines
        ))

        # Identify modified common functions
        modified = common & (old_changed | new_changed)

        # Return structured results in sorted order
        return {
            "added": sorted(added),
            "deleted": sorted(deleted),
            "modified": sorted(modified)
        }

    def analyze_file(
        self, file_path: str,
        base: str = "HEAD~1",
        target: str = "HEAD"
    ):

        # Check file existence in both commits
        old_exists = self.git_engine.file_exists(
            file_path, base
        )

        new_exists = self.git_engine.file_exists(
            file_path, target
        )

        # Reject files missing from both commits
        if not old_exists and not new_exists:
            raise ValueError("File not found in either commit")

        # Retrieve actual changed lines
        changes = self.git_engine.get_changed_lines(
            file_path, base, target
        )

        # Retrieve old source if the file existed
        old_source = (
            self.git_engine.get_file_content(file_path, base)
            if old_exists else ""
        )

        # Retrieve new source if the file exists
        new_source = (
            self.git_engine.get_file_content(file_path, target)
            if new_exists else ""
        )

        # Classify function changes
        result = self.classify_changes(
            old_source,
            new_source,
            changes["added_lines"],
            changes["deleted_lines"]
        )

        # Determine file status
        if not old_exists:
            status = "added"

        elif not new_exists:
            status = "deleted"

        elif changes["added_lines"] or changes["deleted_lines"]:
            status = "modified"

        else:
            status = "unchanged"

        # Return structured results
        return {
            "file_path": file_path,
            "file_status": status,
            **result
        }
    def analyze_function_impact(
        self, source_code: str,
        changed_functions: list[str]
    ):

        # Return an empty result if no functions changed
        if not changed_functions:
            return []

        # Initialize our existing impact analysis engine
        engine = ImpactAnalyzer(source_code)

        # Find potentially affected functions using reverse BFS
        affected = engine.analyze_multiple_changes(
            changed_functions
        )

        # Return affected functions and their distances
        return affected
    
    def merge_impact(self, old_impact, new_impact):

        # Store affected functions and minimum distances
        combined = {}

        # Combine impact results from both versions
        for item in old_impact + new_impact:

            name = item["function"]
            distance = item["distance"]

            # Keep the shortest impact distance
            if name not in combined or distance < combined[name]:
                combined[name] = distance

        # Convert dictionary into structured results
        return [
            {"function": name, "distance": distance}
            for name, distance in combined.items()
        ]
    def generate_dependency_graph(
        self,
        source_code: str,
        changes: dict,
        affected: list
    ):

        # Reuse our existing dependency graph engine
        engine = DependencyGraph(source_code)

        # Extract actual nodes and edges
        graph_data = engine.analyze()

        # Store affected functions with their distances
        impact_map = {
            item["function"]: item["distance"]
            for item in affected
        }

        # Assign a status to every function node
        for node in graph_data["nodes"]:

            name = node["id"]

            if name in changes["added"]:
                status = "added"

            elif name in changes["deleted"]:
                status = "deleted"

            elif name in changes["modified"]:
                status = "modified"

            elif name in impact_map:
                if impact_map[name] == 1:
                    status = "direct"
                else:
                    status = "indirect"

            else:
                status = "unaffected"

            # Attach visualization metadata
            node["status"] = status
            node["distance"] = impact_map.get(name)

        return graph_data
    
    def generate_impact_report(
        self, file_path: str,
        base: str = "HEAD~1",
        target: str = "HEAD"
    ):

        # Resolve both revisions to fixed commit hashes
        base = self.git_engine._validate_revision(base)
        target = self.git_engine._validate_revision(target)

        # Automatically detect function changes
        changes = self.analyze_file(
            file_path, base, target
        )

        # Retrieve original source code if it exists
        old_source = (
            self.git_engine.get_file_content(file_path, base)
            if self.git_engine.file_exists(file_path, base)
            else ""
        )

        # Retrieve modified source code if it exists
        new_source = (
            self.git_engine.get_file_content(file_path, target)
            if self.git_engine.file_exists(file_path, target)
            else ""
        )
            # Extract function names from both Git versions
        old_functions = set(self.extract_functions(old_source))
        new_functions = set(self.extract_functions(new_source))

        # Count distinct functions across both versions
        total_functions = len(old_functions | new_functions)

        # Functions to analyze in the old dependency graph
        old_changed = changes["deleted"] + changes["modified"]

        # Functions to analyze in the new dependency graph
        new_changed = changes["added"] + changes["modified"]

        # Analyze impact in both versions
        old_impact = self.analyze_function_impact(
            old_source, old_changed
        )

        new_impact = self.analyze_function_impact(
            new_source, new_changed
        )

        # Merge results and retain minimum distances
        affected = self.merge_impact(
            old_impact, new_impact
        )

        # Collect all directly changed functions
        all_changed = set(
            changes["added"] +
            changes["deleted"] +
            changes["modified"]
        )

        # Exclude directly changed functions from affected callers
        affected = [
            item for item in affected
            if item["function"] not in all_changed
        ]
                # Count directly affected functions
        direct_count = sum(
            1 for item in affected
            if item["distance"] == 1
        )

        # Find maximum impact propagation distance
        max_distance = max(
            (item["distance"] for item in affected),
            default=0
        )
                # Generate graph for the original Git revision
        old_graph = self.generate_dependency_graph(
            old_source,
            changes,
            old_impact
        )

        # Generate graph for the modified Git revision
        new_graph = self.generate_dependency_graph(
            new_source,
            changes,
            new_impact
        )

        # Initialize the risk engine
        risk_engine = RiskAnalyzer()

        # Automatically calculate risk
        risk_report = risk_engine.calculate_risk(
            total_functions=total_functions,
            affected_count=len(affected),
            direct_count=direct_count,
            added=len(changes["added"]),
            modified=len(changes["modified"]),
            deleted=len(changes["deleted"]),
            max_distance=max_distance
        )

                # Return complete impact and risk report
        return {
            **changes,

            "summary": {
                "total_functions": total_functions,
                "total_added": len(changes["added"]),
                "total_deleted": len(changes["deleted"]),
                "total_modified": len(changes["modified"]),
                "total_changed": len(all_changed),
                "total_affected": len(affected),
                "direct_impact_count": direct_count,
                "max_propagation_depth": max_distance
            },

            "affected_functions": affected,
            "old_impact": old_impact,
            "new_impact": new_impact,

                        # Dependency graphs for both Git revisions
            "dependency_graph": {
                "old": old_graph,
                "new": new_graph
            },

            # Include automatic risk analysis
            "risk_analysis": risk_report
        }
    def generate_complete_report(self, file_path: str,
                                 test_source: str,
                                 base: str = "HEAD~1",
                                 target: str = "HEAD"):

        # Resolve Git revisions into fixed commit hashes
        base = self.git_engine._validate_revision(base)
        target = self.git_engine._validate_revision(target)

        # Generate existing change, impact and risk report
        report = self.generate_impact_report(
            file_path, base, target
        )

        # Retrieve source code from the target commit
        if self.git_engine.file_exists(file_path, target):
            source_code = self.git_engine.get_file_content(
                file_path, target
            )
        else:
            source_code = ""
                    # Combine added and modified functions
        changed = report["added"] + report["modified"]

        # Retrieve affected functions and distances
        affected = report["affected_functions"]

        # Initialize test recommendation engine
        recommender = TestRecommender(test_source)

        # Generate test recommendation report
        test_report = recommender.generate_report(
            source_code,
            changed,
            affected
        )

        # Attach recommendations to the existing report
        report["test_recommendations"] = test_report

        return report
    

    def generate_intelligent_report(
        self,
        file_path: str,
        test_source: str,
        base: str = "HEAD~1",
        target: str = "HEAD"
    ):

        # Generate complete deterministic analysis
        report = self.generate_complete_report(
            file_path,
            test_source,
            base,
            target
        )

        # Initialize AI explanation engine
        ai_engine = AIExplainer()

        # Generate AI explanation or fallback
        ai_report = ai_engine.generate_explanation(report)

        # Attach explanation to original report
        report["ai_explanation"] = ai_report

        # Return complete intelligent report
        return report