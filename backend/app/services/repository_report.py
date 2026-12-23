from app.services.repository_impact import RepositoryImpact
from app.services.risk_analyzer import RiskAnalyzer
from app.services.repository_test_recommender import (
    RepositoryTestRecommender
)


class RepositoryReport:

    def __init__(self, analyzer):

        self.analyzer = analyzer

        self.impact_engine = RepositoryImpact(analyzer)

        self.risk_engine = RiskAnalyzer()

        self.test_engine = RepositoryTestRecommender(
            self.impact_engine
        )

    def generate_report(self):

        # Generate repository impact report
        report = self.impact_engine.generate_report()

        summary = report["summary"]

        # Calculate risk score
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

        # Generate regression test recommendations
        report["test_recommendations"] = (
            self.test_engine.generate_report(report)
        )

        # Attach Git revision details
        report["base_commit"] = self.analyzer.base_commit

        report["target_commit"] = self.analyzer.target_commit

        report["changed_files"] = (
            self.analyzer.get_changed_files()
        )

        return report