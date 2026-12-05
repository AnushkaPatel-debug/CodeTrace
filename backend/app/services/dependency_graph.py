import ast
import networkx as nx


class DependencyGraph(ast.NodeVisitor):

    def __init__(self, source_code: str):
        self.tree = ast.parse(source_code)
        self.graph = nx.DiGraph()

        self.scope = []
        self.functions = {}
        self.calls = []
        self.unresolved_calls = []

    def visit_ClassDef(self, node):
        self.scope.append(("class", node.name))

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()

    def visit_FunctionDef(self, node):
        qualified_name = ".".join(
            [name for _, name in self.scope]
            + [node.name]
        )

        self.functions[qualified_name] = {
            "name": node.name,
            "qualified_name": qualified_name,
            "start_line": node.lineno,
            "end_line": node.end_lineno
        }

        self.graph.add_node(
            qualified_name,
            **self.functions[qualified_name]
        )

        self.scope.append(("function", node.name))

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()

    def visit_AsyncFunctionDef(self, node):
        self.visit_FunctionDef(node)

    def visit_Call(self, node):

        if self.scope and self.scope[-1][0] == "function":

            caller = ".".join(
                name for _, name in self.scope
            )

            self.calls.append({
                "caller": caller,
                "target": ast.unparse(node.func),
                "line": node.lineno,
                "scope": self.scope.copy()
            })

        self.generic_visit(node)

    def resolve_call(self, call):

        target = call["target"]
        scope = call["scope"]

        # Resolve self.method() calls
        if target.startswith("self."):

            for i in range(len(scope) - 1, -1, -1):

                if scope[i][0] == "class":

                    class_name = ".".join(
                        name for _, name in scope[:i + 1]
                    )

                    candidate = (
                        class_name + "." + target[5:]
                    )

                    if candidate in self.functions:
                        return candidate

                    break

        # Resolve simple function names
        elif target.isidentifier():

            for i in range(len(scope), -1, -1):

                if i > 0 and scope[i - 1][0] == "class":
                    continue

                prefix = [
                    name for _, name in scope[:i]
                ]

                candidate = ".".join(
                    prefix + [target]
                )

                if candidate in self.functions:
                    return candidate

        return None

    def build(self):

        self.graph.clear()
        self.functions.clear()
        self.calls.clear()
        self.unresolved_calls.clear()
        self.scope.clear()

        self.visit(self.tree)

        for call in self.calls:

            caller = call["caller"]
            callee = self.resolve_call(call)

            if callee is not None:

                if self.graph.has_edge(caller, callee):

                    self.graph[caller][callee][
                        "call_count"
                    ] += 1

                    self.graph[caller][callee][
                        "lines"
                    ].append(call["line"])

                else:

                    self.graph.add_edge(
                        caller,
                        callee,
                        call_count=1,
                        lines=[call["line"]]
                    )

            else:

                self.unresolved_calls.append({
                    "caller": caller,
                    "target": call["target"],
                    "line": call["line"]
                })

        return self.graph

    def analyze(self):

        self.build()

        return {
            "summary": {
                "total_nodes": self.graph.number_of_nodes(),
                "total_edges": self.graph.number_of_edges(),
                "total_calls": len(self.calls),
                "unresolved_calls": len(
                    self.unresolved_calls
                )
            },

            "nodes": [
                {"id": node, **data}
                for node, data in self.graph.nodes(data=True)
            ],

            "edges": [
                {
                    "source": source,
                    "target": target,
                    **data
                }
                for source, target, data
                in self.graph.edges(data=True)
            ],

            "unresolved_calls": self.unresolved_calls
        }