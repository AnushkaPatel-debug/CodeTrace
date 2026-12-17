import json
from app.services.risk_analyzer import RiskAnalyzer

# Initialize the risk analyzer
engine = RiskAnalyzer()

# Calculate complete risk report
result = engine.calculate_risk(
    total_functions=20,
    affected_count=10,
    direct_count=4,
    added=1,
    modified=2,
    deleted=1,
    max_distance=4
)

# Display formatted JSON output
print(json.dumps(result, indent=4))


def generate_explanations(
        self, scores: dict, max_distance: int
    ):

        # Generate human-readable risk explanations
        explanations = [
            f"{scores['affected_percentage']}% of functions "
            "are potentially affected.",

            f"{scores['direct_impact']}% of affected functions "
            "are directly dependent.",

            f"Average change severity is "
            f"{scores['change_severity']}/100.",

            f"Changes propagate up to {max_distance} "
            "dependency levels.",

            f"{scores['changed_percentage']}% of total "
            "functions have been changed."
        ]

        return explanations

    