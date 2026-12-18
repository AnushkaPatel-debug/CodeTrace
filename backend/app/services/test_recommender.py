import ast
from app.services.dependency_graph import DependencyGraph

class TestRecommender:

    def __init__(self, test_source: str):

        # Store the original test source code
        self.test_source = test_source

        # Convert source code into an AST
        self.tree = ast.parse(test_source)

        # Store discovered test functions
        self.test_functions = {}

    def discover_tests(self):

        # Clear previously discovered tests
        self.test_functions.clear()

        # Traverse module-level statements
        for node in self.tree.body:

            # Discover standalone test functions
            if isinstance(node, (ast.FunctionDef,
                                 ast.AsyncFunctionDef)):
                self.register_test(node)

            # Discover test methods inside classes
            elif isinstance(node, ast.ClassDef):

                for method in node.body:

                    if isinstance(method, (ast.FunctionDef,
                                           ast.AsyncFunctionDef)):
                        self.register_test(method, node.name)

        return self.test_functions
    def register_test(self, node, class_name=None):

        # Ignore ordinary helper functions
        if not node.name.startswith("test_"):
            return

        # Generate a unique qualified name
        if class_name:
            name = f"{class_name}.{node.name}"
        else:
            name = node.name

               # Store test information and function calls
        self.test_functions[name] = {
            "name": node.name,
            "qualified_name": name,
            "start_line": node.lineno,
            "end_line": node.end_lineno,

            # Extract functions called by this test
            "calls": self.extract_test_calls(node)
        }

    def extract_test_calls(self, node):

        # Store unique function calls
        calls = set()

        # Traverse nodes inside the test function
        for child in ast.walk(node):

            # Identify function call expressions
            if isinstance(child, ast.Call):

                # Convert the called expression into text
                function_name = ast.unparse(child.func)

                # Store the function name
                calls.add(function_name)

        # Return calls in sorted order
        return sorted(calls)
    
    def map_tests_to_functions(self, source_code: str):

        # Build the source dependency graph
        engine = DependencyGraph(source_code)
        graph = engine.build()

        # Store all source function names
        source_functions = set(graph.nodes)

        # Discover tests and their calls
        tests = self.discover_tests()

        # Store test-to-function mappings
        mappings = {}

        for name, details in tests.items():

            # Match calls with source functions
            matched = set(details["calls"]) & source_functions

            # Store matched functions
            mappings[name] = sorted(matched)

        return mappings
    
    def identify_relevant_tests(self, source_code: str,
                                changed_functions: list[str],
                                affected_functions: list[str]):

        # Get test-to-function mappings
        mappings = self.map_tests_to_functions(source_code)

        # Combine changed and affected functions
        relevant = set(changed_functions) | set(affected_functions)

        # Store recommended tests
        recommended = []

        for test_name, functions in mappings.items():

            # Find functions relevant to this change
            matched = set(functions) & relevant

            if matched:
                recommended.append({
                    "test_name": test_name,
                    "matched_functions": sorted(matched)
                })

        return recommended
    
    def calculate_priority(self, matched_functions,
                           changed_functions, impact_distances):

        # Check whether a test covers a changed function
        if set(matched_functions) & set(changed_functions):
            return "CRITICAL"

        # Check for directly affected functions
        for function in matched_functions:
            if impact_distances.get(function) == 1:
                return "HIGH"

        # Check for indirectly affected functions
        for function in matched_functions:
            if impact_distances.get(function, 0) > 1:
                return "MEDIUM"

        # No identified impact
        return "LOW"
    
    def calculate_test_reduction(self, total_tests: int,
                                 recommended_tests: int):

        # Validate test counts
        if not 0 <= recommended_tests <= total_tests:
            raise ValueError("Invalid test counts")

        # Prevent division by zero
        if total_tests == 0:
            return 0.0

        # Calculate tests not recommended
        remaining = total_tests - recommended_tests

        # Calculate potential reduction percentage
        reduction = (remaining / total_tests) * 100

        # Round to two decimal places
        return round(reduction, 2)
    
    def generate_report(self, source_code: str,
                        changed_functions: list[str],
                        affected_functions: list[dict]):

        # Convert affected functions into a distance dictionary
        distances = {
            item["function"]: item["distance"]
            for item in affected_functions
        }

        # Identify relevant tests
        recommended = self.identify_relevant_tests(
            source_code,
            changed_functions,
            list(distances.keys())
        )

        # Assign priority to every recommended test
        for test in recommended:
            test["priority"] = self.calculate_priority(
                test["matched_functions"],
                changed_functions,
                distances
            )


                    # Define priority ranking
        priority_order = {
            "CRITICAL": 0,
            "HIGH": 1,
            "MEDIUM": 2,
            "LOW": 3
        }

        # Sort tests from highest to lowest priority
        recommended.sort(
            key=lambda test: priority_order[test["priority"]]
        )

        # Calculate test statistics
        total = len(self.test_functions)
        count = len(recommended)

        reduction = self.calculate_test_reduction(total, count)

        # Return the complete structured report
        return {
            "summary": {
                "total_tests": total,
                "recommended_tests": count,
                "other_tests": total - count,
                "potential_test_reduction": reduction
            },
            "recommended_tests": recommended
        }
    
    