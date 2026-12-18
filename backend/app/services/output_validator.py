import re

from app.services.prompt_builder import PromptBuilder
class OutputValidator:

    def __init__(self):

        # Required sections in every AI explanation
        self.required_sections = [
            "Change Summary:",
            "Direct Impact:",
            "Indirect Impact:",
            "Risk Explanation:",
            "Testing Recommendation:"
        ]

    def validate_priorities(self, explanation: str, report: dict):

        # Extract original test recommendations
        builder = PromptBuilder()
        context = builder.extract_context(report)

        # Extract testing recommendation section
        sections = self.extract_sections(explanation)

        testing_text = sections.get(
            "Testing Recommendation:", ""
        )

        errors = []

        # Check each recommended test
        for test in context["recommended_tests"]:

            test_name = test["test_name"]
            priority = test["priority"]

            # Find lines containing the test name
            matching_lines = [
                line
                for line in testing_text.splitlines()
                if self.contains_name(line, test_name)
            ]

            # Check whether test is missing
            if not matching_lines:
                errors.append(
                    f"Missing test: {test_name}"
                )
                continue

            # Check priority on the same line
            valid_priority = any(
                self.contains_name(
                    line.upper(),
                    priority.upper()
                )
                for line in matching_lines
            )

            if not valid_priority:
                errors.append(
                    f"Incorrect priority for {test_name}: "
                    f"expected {priority}"
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    def validate(self, explanation: str, report: dict):

        # Execute all four validation methods
        section_result = self.validate_sections(explanation)

        fact_result = self.validate_facts(
            explanation, report
        )

        impact_result = self.validate_impact(
            explanation, report
        )

        priority_result = self.validate_priorities(
            explanation, report
        )

        # Collect all validation errors
        errors = []

        for section in section_result["missing_sections"]:
            errors.append(f"Missing section: {section}")

        errors.extend(fact_result["errors"])
        errors.extend(impact_result["errors"])
        errors.extend(priority_result["errors"])

        # Return combined validation report
        return {
            "valid": len(errors) == 0,

            "checks": {
                "sections": section_result["valid"],
                "facts": fact_result["valid"],
                "impact": impact_result["valid"],
                "priorities": priority_result["valid"]
            },

            "total_errors": len(errors),
            "errors": errors
        }

    def validate_impact(self, explanation: str, report: dict):

        builder = PromptBuilder()
        context = builder.extract_context(report)

        # Extract individual sections
        sections = self.extract_sections(explanation)

        direct_text = sections.get("Direct Impact:", "")
        indirect_text = sections.get("Indirect Impact:", "")

        errors = []

        # Validate directly affected functions
        for function in context["direct_impact"]:

            if not self.contains_name(direct_text, function):
                errors.append(
                    f"Missing direct impact: {function}"
                )

            if self.contains_name(indirect_text, function):
                errors.append(
                    f"Incorrect indirect impact: {function}"
                )

        # Validate indirectly affected functions
        for function in context["indirect_impact"]:

            if not self.contains_name(indirect_text, function):
                errors.append(
                    f"Missing indirect impact: {function}"
                )

            if self.contains_name(direct_text, function):
                errors.append(
                    f"Incorrect direct impact: {function}"
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def extract_sections(self, explanation: str):

        sections = {}
        current_section = None

        # Create case-insensitive heading lookup
        headings = {
            section.lower(): section
            for section in self.required_sections
        }

        # Process explanation line by line
        for line in explanation.splitlines():

            line = line.strip()

            # Identify section heading
            if line.lower() in headings:

                current_section = headings[line.lower()]
                sections[current_section] = ""

            # Store content under current section
            elif current_section is not None:

                sections[current_section] += line + "\n"

        return sections

    def contains_name(self, text: str, name: str):

        # Match complete names instead of partial names
        pattern = r"(?<![\w.])" + re.escape(name) + r"(?![\w.])"

        return re.search(pattern, text) is not None
    

    def validate_facts(self, explanation: str, report: dict):

        # Extract original analysis facts
        builder = PromptBuilder()
        context = builder.extract_context(report)

        errors = []

        # Combine expected function names
        functions = (
            context["added_functions"]
            + context["modified_functions"]
            + context["deleted_functions"]
            + context["direct_impact"]
            + context["indirect_impact"]
        )

        # Check whether expected functions are mentioned
        for function in functions:

            if not self.contains_name(explanation, function):
                errors.append(
                    f"Missing function: {function}"
                )

        # Validate expected risk score
        risk_score = context["risk_score"]

        if risk_score is not None:

            pattern = (
                r"(?<![\w.])"
                + re.escape(str(risk_score))
                + r"(?![\w.])"
            )

            if not re.search(pattern, explanation):
                errors.append(
                    f"Missing expected risk score: {risk_score}"
                )

        # Validate expected risk level
        risk_level = context["risk_level"]

        if risk_level is not None:

            if not self.contains_name(
                explanation.upper(),
                risk_level.upper()
            ):
                errors.append(
                    f"Missing expected risk level: {risk_level}"
                )

        # Validate recommended test names
        for test in context["recommended_tests"]:

            test_name = test["test_name"]

            if not self.contains_name(explanation, test_name):
                errors.append(
                    f"Missing recommended test: {test_name}"
                )

        return {
            "valid": len(errors) == 0,
            "errors": errors
        }

    def validate_sections(self, explanation: str):

        # Store missing sections
        missing = []

        # Normalize text for case-insensitive matching
        normalized = explanation.lower()

        # Check every required section
        for section in self.required_sections:

            if section.lower() not in normalized:
                missing.append(section)

        # Return validation result
        return {
            "valid": len(missing) == 0,
            "missing_sections": missing
        }