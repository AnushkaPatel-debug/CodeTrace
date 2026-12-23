import ast


class FunctionCollector(ast.NodeVisitor):

    def __init__(self):

        self.functions = {}
        self.scope = []

    def visit_ClassDef(self, node):

        self.scope.append(node.name)

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()

    def visit_FunctionDef(self, node):

        qualified_name = ".".join(
            self.scope + [node.name]
        )

        self.functions[qualified_name] = {
            "name": node.name,
            "start_line": node.lineno,
            "end_line": node.end_lineno,
            "node": node,
            "signature": ast.dump(
                node,
                include_attributes=False
            )
        }

        self.scope.append(node.name)

        for statement in node.body:
            self.visit(statement)

        self.scope.pop()

    def visit_AsyncFunctionDef(self, node):

        self.visit_FunctionDef(node)

    def collect(self, source_code):

        self.functions.clear()
        self.scope.clear()

        tree = ast.parse(source_code)

        self.visit(tree)

        return self.functions