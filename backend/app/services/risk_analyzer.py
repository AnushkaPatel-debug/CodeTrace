class RiskAnalyzer:

    def __init__(self):

        # Define weights for all risk factors
        self.weights = {
            "affected_percentage": 0.35,
            "direct_impact": 0.25,
            "change_severity": 0.20,
            "propagation_depth": 0.10,
            "changed_percentage": 0.10
        }

    def classify_risk(self, score: float):

        # Validate the risk score
        if not 0 <= score <= 100:
            raise ValueError(
                "Risk score must be between 0 and 100"
            )

        # Classify risk into four categories
        if score < 30:
            return "LOW"

        elif score < 60:
            return "MEDIUM"

        elif score < 80:
            return "HIGH"

        else:
            return "CRITICAL"

    def calculate_affected_score(
        self, affected_count: int, total_functions: int
    ):

        # Validate function counts
        if not 0 <= affected_count <= total_functions:
            raise ValueError("Invalid function counts")

        # Prevent division by zero
        if total_functions == 0:
            return 0.0

        # Calculate affected function percentage
        score = (affected_count / total_functions) * 100

        # Round to two decimal places
        return round(score, 2)
    def calculate_direct_score(
        self, direct_count: int, affected_count: int
    ):

        # Validate direct and affected function counts
        if not 0 <= direct_count <= affected_count:
            raise ValueError("Invalid direct impact counts")

        # Prevent division by zero
        if affected_count == 0:
            return 0.0

        # Calculate the percentage of direct impact
        score = (direct_count / affected_count) * 100

        # Return normalized risk score
        return round(score, 2)
    
    def calculate_severity_score(
        self, added: int, modified: int, deleted: int
    ):

        # Reject negative function counts
        if min(added, modified, deleted) < 0:
            raise ValueError("Invalid change counts")

        # Calculate total changed functions
        total = added + modified + deleted

        # Prevent division by zero
        if total == 0:
            return 0.0

        # Assign severity based on change type
        severity = (
            added * 30 +
            modified * 70 +
            deleted * 100
        )

        # Calculate average severity
        score = severity / total

        return round(score, 2)
    

    def calculate_depth_score(self, max_distance: int):

        # Reject negative impact distances
        if max_distance < 0:
            raise ValueError("Invalid impact distance")

        # Define the maximum scoring threshold
        depth_threshold = 5

        # Normalize the impact distance
        score = (max_distance / depth_threshold) * 100

        # Ensure the score never exceeds 100
        return round(min(score, 100.0), 2)
    


    def calculate_changed_score(
        self, changed_count: int, total_functions: int
    ):

        # Validate function counts
        if not 0 <= changed_count <= total_functions:
            raise ValueError("Invalid changed function counts")

        # Prevent division by zero
        if total_functions == 0:
            return 0.0

        # Calculate changed function percentage
        score = (changed_count / total_functions) * 100

        # Round the score
        return round(score, 2)
    

    def calculate_risk(
        self, total_functions: int,
        affected_count: int, direct_count: int,
        added: int, modified: int, deleted: int,
        max_distance: int
    ):

        # Calculate total changed functions
        changed_count = added + modified + deleted

        # Validate combined function counts
        if changed_count + affected_count > total_functions:
            raise ValueError("Invalid total function counts")

        # Calculate all five individual risk scores
        scores = {
            "affected_percentage":
                self.calculate_affected_score(
                    affected_count, total_functions
                ),

            "direct_impact":
                self.calculate_direct_score(
                    direct_count, affected_count
                ),

            "change_severity":
                self.calculate_severity_score(
                    added, modified, deleted
                ),

            "propagation_depth":
                self.calculate_depth_score(max_distance),

            "changed_percentage":
                self.calculate_changed_score(
                    changed_count, total_functions
                )
        }

        # Store weighted contributions
        contributions = {}

        for factor, score in scores.items():
            contributions[factor] = round(
                score * self.weights[factor], 2
            )

        # Calculate final risk score
        final_score = round(
            sum(contributions.values()), 2
        )

                # Return structured risk analysis with explanations
        return {
            "risk_score": final_score,
            "risk_level": self.classify_risk(final_score),
            "factor_scores": scores,
            "weighted_contributions": contributions,

            # Explain the factors behind the risk score
            "explanations": self.generate_explanations(
                scores, max_distance
            )
        }
    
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