import networkx as nx

graph = nx.DiGraph()

graph.add_edge("place_order", "checkout")
graph.add_edge("checkout", "payment")
graph.add_edge("payment", "validate_card")

print("Nodes:", list(graph.nodes()))
print("Edges:", list(graph.edges()))

print("Successors:", list(graph.successors("payment")))
print("Predecessors:", list(graph.predecessors("payment")))
from collections import deque

def reverse_bfs(graph, changed_function):
    visited = {changed_function}
    queue = deque([changed_function])
    affected = []

    while queue:
        current = queue.popleft()

        for caller in graph.predecessors(current):
            if caller not in visited:
                visited.add(caller)
                affected.append(caller)
                queue.append(caller)

    return affected

print("Affected:", reverse_bfs(graph, "validate_card"))