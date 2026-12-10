from collections import deque
from app.services.dependency_graph import DependencyGraph


class ImpactAnalyzer:
    def __init__(self, source_code: str):
        self.engine = DependencyGraph(source_code)
        self.graph = self.engine.build()

    def find_affected(self, changed_function: str):
        if changed_function not in self.graph:
            raise ValueError("Function not found in dependency graph")

        visited = {changed_function}
        queue = deque([(changed_function, 0)])
        affected = []

        while queue:
            current, distance = queue.popleft()

            for caller in self.graph.predecessors(current):
                if caller not in visited:
                    visited.add(caller)
                    affected.append({
                        "function": caller,
                        "distance": distance + 1
                    })
                    queue.append((caller, distance + 1))

        return affected
    
    def classify_impact(self, changed_function: str):
        affected = self.find_affected(changed_function)

        direct = []
        indirect = []

        for item in affected:
            if item["distance"] == 1:
                direct.append(item)
            else:
                indirect.append(item)

        return {
            "direct_impact": direct,
            "indirect_impact": indirect
        }
    def find_impact_paths(self, changed_function: str):
        if changed_function not in self.graph:
            raise ValueError("Function not found in dependency graph")

        paths = {changed_function: [changed_function]}
        queue = deque([changed_function])

        while queue:
            current = queue.popleft()

            for caller in self.graph.predecessors(current):
                if caller not in paths:
                    paths[caller] = paths[current] + [caller]
                    queue.append(caller)

        paths.pop(changed_function)

        return paths 
    
    def calculate_impact_percentage(self, changed_function: str):
        affected = self.find_affected(changed_function)

        total_functions = self.graph.number_of_nodes()
        affected_count = len(affected)

        percentage = (affected_count / total_functions) * 100

        return round(percentage, 2)
    def analyze_multiple_changes(self, changed_functions: list[str]):

        # Remove duplicate modified functions
        changed = set(changed_functions)

        # Store unique affected functions and their distances
        combined = {}

        # Analyze each modified function separately
        for function in changed_functions:
            affected = self.find_affected(function)

            for item in affected:
                name = item["function"]
                distance = item["distance"]

                # Exclude functions that are themselves modified
                if name in changed:
                    continue

                # Keep the shortest impact distance
                if name not in combined or distance < combined[name]:
                    combined[name] = distance

        # Convert dictionary into a structured list
        return [
            {"function": name, "distance": distance}
            for name, distance in combined.items()
        ]
    
    def generate_report(self, changed_function: str):

        # Classify direct and indirect impact
        impact = self.classify_impact(changed_function)

        # Find propagation paths
        paths = self.find_impact_paths(changed_function)

        # Calculate potential impact percentage
        percentage = self.calculate_impact_percentage(
            changed_function
        )

        # Count direct and indirect affected functions
        direct_count = len(impact["direct_impact"])
        indirect_count = len(impact["indirect_impact"])

                # Generate a structured impact analysis report
        return {
            "changed_function": changed_function,
            "summary": {
                "total_functions": self.graph.number_of_nodes(),
                "total_affected": direct_count + indirect_count,
                "direct_impact_count": direct_count,
                "indirect_impact_count": indirect_count,
                "impact_percentage": percentage
            },
            "direct_impact": impact["direct_impact"],
            "indirect_impact": impact["indirect_impact"],
            "propagation_paths": paths
        }
    

    