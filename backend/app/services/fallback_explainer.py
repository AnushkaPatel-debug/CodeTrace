from app.services.prompt_builder import PromptBuilder


class FallbackExplainer:

    def __init__(self):

        self.prompt_builder = PromptBuilder()

    def format_functions(self, functions: list):

        # Handle empty function lists
        if not functions:
            return "None"

        # Convert list into comma-separated text
        return ", ".join(functions)

    def generate_explanation(self, report: dict):

        # Extract original analysis facts
        context = self.prompt_builder.extract_context(report)

        # Store explanation lines
        lines = []

        # Change summary
        lines.append("Change Summary:")

        lines.append(
            "Added Functions: "
            + self.format_functions(context["added_functions"])
        )

        lines.append(
            "Modified Functions: "
            + self.format_functions(context["modified_functions"])
        )

        lines.append(
            "Deleted Functions: "
            + self.format_functions(context["deleted_functions"])
        )

        # Direct impact
        lines.append("\nDirect Impact:")

        lines.append(
            self.format_functions(context["direct_impact"])
        )

        # Indirect impact
        lines.append("\nIndirect Impact:")

        lines.append(
            self.format_functions(context["indirect_impact"])
        )

        # Risk explanation
        lines.append("\nRisk Explanation:")

        score = context["risk_score"]
        level = context["risk_level"]

        if score is not None and level is not None:

            lines.append(
                f"CodeTrace calculated a risk score "
                f"of {score}/100 with {level} risk."
            )

        else:
            lines.append("Risk analysis is unavailable.")

        # Testing recommendations
        lines.append("\nTesting Recommendation:")

        tests = context["recommended_tests"]

        if not tests:
            lines.append("No relevant tests identified.")

        else:

            for test in tests:

                lines.append(
                    f'{test["test_name"]}: {test["priority"]}'
                )

        # Combine all lines into a single explanation
        return "\n".join(lines)