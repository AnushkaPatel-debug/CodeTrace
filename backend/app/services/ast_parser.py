
import ast


class ASTParser:

    def __init__(self, source_code: str):
        self.source_code = source_code
        self.tree = ast.parse(source_code)

    def extract_functions(self):
        functions = []

        for node in ast.walk(self.tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append({
                    "name": node.name,
                    "start_line": node.lineno,
                    "end_line": node.end_lineno,
                    "parameters": [
                        arg.arg for arg in node.args.args
                    ]
                })

        return functions

    def extract_classes(self):
        classes = []

        for node in ast.walk(self.tree):
            if isinstance(node, ast.ClassDef):
                classes.append({
                    "name": node.name,
                    "start_line": node.lineno,
                    "end_line": node.end_lineno
                })

        return classes

    def extract_imports(self):
        imports = []

        for node in ast.walk(self.tree):

            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        "module": alias.name,
                        "alias": alias.asname,
                        "line": node.lineno
                    })

            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    imports.append({
                        "module": node.module,
                        "name": alias.name,
                        "alias": alias.asname,
                        "level": node.level,
                        "line": node.lineno
                    })

        return imports

    def extract_calls(self):
        calls = []

        for node in ast.walk(self.tree):
            if isinstance(node, ast.Call):
                calls.append({
                    "function": ast.unparse(node.func),
                    "line": node.lineno
                })

        return calls

    def analyze(self):
        return {
            "functions": self.extract_functions(),
            "classes": self.extract_classes(),
            "imports": self.extract_imports(),
            "calls": self.extract_calls()
        }
