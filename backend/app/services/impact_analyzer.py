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