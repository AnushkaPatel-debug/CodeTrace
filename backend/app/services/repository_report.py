from app.services.repository_impact import RepositoryImpact
from app.services.risk_analyzer import RiskAnalyzer
from app.services.repository_test_recommender import (
    RepositoryTestRecommender
)


class RepositoryReport:

    def __init__(self, analyzer, repository_url=None):

        self.analyzer = analyzer
        self.repository_url = repository_url

        self.impact_engine = RepositoryImpact(analyzer)
        self.risk_engine = RiskAnalyzer()

        self.test_engine = RepositoryTestRecommender(
            self.impact_engine
        )

    # Convert NetworkX graph into frontend-compatible data
    def serialize_graph(self, graph, builder, distances, report):

        nodes = []
        edges = []

        skipped_files = set(report["skipped_files"])

        production = self.impact_engine.get_production_functions(
            graph,
            skipped_files
        )

        for node in sorted(production):

            metadata = graph.nodes[node]

            distance = distances.get(node)

            if node in report["added"]:
                status = "added"

            elif node in report["modified"]:
                status = "modified"

            elif node in report["deleted"]:
                status = "deleted"

            elif distance == 1:
                status = "direct"

            elif distance is not None and distance > 1:
                status = "indirect"

            else:
                status = "unaffected"

            nodes.append({
                "id": node,
                "name": metadata["name"],
                "qualified_name": metadata["qualified_name"],
                "file_path": metadata["file_path"],
                "start_line": metadata["start_line"],
                "end_line": metadata["end_line"],
                "status": status,
                "distance": distance
            })

        for source, target, metadata in graph.edges(data=True):

            if source not in production or target not in production:
                continue

            edges.append({
                "source": source,
                "target": target,
                "call_count": metadata.get("call_count", 0),
                "lines": metadata.get("lines", [])
            })

        unresolved = [
            call for call in builder.unresolved_calls
            if call["caller"] in production
        ]

        return {
            "nodes": nodes,
            "edges": edges,

            "summary": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "total_calls": sum(
                    edge["call_count"] for edge in edges
                ) + len(unresolved),
                "unresolved_calls": len(unresolved)
            },

            "unresolved_calls": unresolved[:100]
        }

    # Generate complete repository analysis
    def generate_report(self):

        report = self.impact_engine.generate_report()

        summary = report["summary"]

        report["risk_analysis"] = (
            self.risk_engine.calculate_risk(

                total_functions=summary["total_functions"],

                affected_count=summary["total_affected"],

                direct_count=summary["direct_impact_count"],

                added=summary["total_added"],

                modified=summary["total_modified"],

                deleted=summary["total_deleted"],

                max_distance=summary["max_propagation_depth"]
            )
        )

        # Generate test recommendations
        report["test_recommendations"] = (
            self.test_engine.generate_report(report)
        )

        # Attach repository details
        report["repository_url"] = self.repository_url

        report["file_path"] = (
            self.repository_url.removeprefix("https://github.com/")
            if self.repository_url
            else "Repository comparison"
        )

        report["file_status"] = "compared"

        report["base_commit"] = self.analyzer.base_commit
        report["target_commit"] = self.analyzer.target_commit

        report["changed_files"] = (
            self.analyzer.get_changed_files()
        )

        report["changed_file_count"] = len(
            report["changed_files"]
        )

        # Serialize original and modified dependency graphs
        report["dependency_graph"] = {

            "old": self.serialize_graph(
                self.impact_engine.old_graph,
                self.impact_engine.old_builder,
                self.impact_engine.old_distances,
                report
            ),

            "new": self.serialize_graph(
                self.impact_engine.new_graph,
                self.impact_engine.new_builder,
                self.impact_engine.new_distances,
                report
            )
        }

        return report