import ast
import networkx as nx

from pathlib import PurePosixPath

from app.services.github_repository import run_git
from app.services.dependency_graph import DependencyGraph
from app.services.function_collector import FunctionCollector


class AssignmentCollector(ast.NodeVisitor):

    def __init__(self):
        self.assignments = {}

    def register(self, target, value):

        if isinstance(target, (ast.Name, ast.Attribute)):

            name = ast.unparse(target)

            self.assignments.setdefault(
                name, []
            ).append(value)

    def visit_Assign(self, node):

        for target in node.targets:
            self.register(target, node.value)

        self.generic_visit(node)

    def visit_AnnAssign(self, node):

        self.register(node.target, node.value)

        self.generic_visit(node)

    def visit_FunctionDef(self, node):
        pass

    def visit_AsyncFunctionDef(self, node):
        pass

    def visit_ClassDef(self, node):
        pass


class RepositoryGraph:

    def __init__(self, analyzer):

        self.analyzer = analyzer

        self.graph = nx.DiGraph()

        self.symbols = {}
        self.class_symbols = set()

        self.file_graphs = {}
        self.skipped_files = []
        self.unresolved_calls = []

    # Convert file paths into Python module names
    def get_module_names(self, file_path):

        path = PurePosixPath(file_path)

        parts = list(path.with_suffix("").parts)

        if parts[-1] == "__init__":
            parts.pop()

        names = [".".join(parts)]

        if parts and parts[0] in (
            "src", "backend", "server", "lib"
        ):

            names.insert(
                0,
                ".".join(parts[1:])
            )

        return [name for name in names if name]

    # Extract imports and aliases
    def get_imports(self, tree, package):

        imports = {}

        for node in tree.body:

            if isinstance(node, ast.Import):

                for item in node.names:

                    alias = (
                        item.asname
                        or item.name.split(".")[0]
                    )

                    imports[alias] = (
                        item.name
                        if item.asname
                        else item.name.split(".")[0]
                    )

            elif isinstance(node, ast.ImportFrom):

                module = node.module or ""

                if node.level:

                    parts = (
                        package.split(".")
                        if package else []
                    )

                    if node.level > len(parts):
                        continue

                    module = ".".join(
                        parts[:len(parts) - node.level + 1]
                        + ([module] if module else [])
                    )

                for item in node.names:

                    if item.name == "*":
                        continue

                    alias = item.asname or item.name

                    imports[alias] = ".".join(
                        part
                        for part in [module, item.name]
                        if part
                    )

        return imports

    # Index functions and classes across repository
    def build_index(self, revision):

        total_bytes = 0

        for file in self.analyzer.get_python_files(revision):

            file_path = file["file_path"]
            object_id = file["object_id"]

            if len(self.file_graphs) >= 500:

                self.skipped_files.append(file_path)
                continue

            if set(PurePosixPath(file_path).parts) & {
                "venv", ".venv", "vendor", "build", "dist"
            }:

                self.skipped_files.append(file_path)
                continue

            try:

                size = int(
                    run_git(
                        self.analyzer.repo_path,
                        ["cat-file", "-s", object_id]
                    )
                )

                if (
                    size > 512 * 1024
                    or total_bytes + size > 12 * 1024 * 1024
                ):

                    self.skipped_files.append(file_path)
                    continue

                total_bytes += size

                source = run_git(
                    self.analyzer.repo_path,
                    ["cat-file", "blob", object_id],
                    raw=True
                )

                engine = DependencyGraph(source)

                engine.build()

                if (
                    self.graph.number_of_nodes()
                    + len(engine.functions) > 5000
                ):

                    self.skipped_files.append(file_path)
                    continue

            except (SyntaxError, ValueError, RecursionError):

                self.skipped_files.append(file_path)
                continue

            modules = self.get_module_names(file_path)

            module = modules[0] if modules else ""

            package = (
                module
                if file_path.endswith("/__init__.py")
                else module.rpartition(".")[0]
            )

            # Register class symbols
            for statement in engine.tree.body:

                if isinstance(statement, ast.ClassDef):

                    for module_name in modules:

                        self.class_symbols.add(
                            f"{module_name}.{statement.name}"
                        )

            self.file_graphs[file_path] = {
                "engine": engine,
                "imports": self.get_imports(
                    engine.tree,
                    package
                )
            }

            # Register functions
            for name, metadata in engine.functions.items():

                qualified_id = f"{file_path}::{name}"

                self.graph.add_node(
                    qualified_id,
                    **metadata,
                    file_path=file_path
                )

                for module_name in modules:

                    symbol = f"{module_name}.{name}"

                    self.symbols.setdefault(
                        symbol, set()
                    ).add(qualified_id)

    # Resolve imported function calls
    def resolve_external_call(self, target, imports):

        first, separator, remaining = target.partition(".")

        if first not in imports:
            return None

        symbol = imports[first]

        if separator:
            symbol += "." + remaining

        matches = self.symbols.get(symbol, set())

        if len(matches) == 1:
            return next(iter(matches))

        return None

    # Identify which class is used to create an object
    def resolve_constructor(
        self,
        constructor,
        imports,
        file_path
    ):

        first, separator, remaining = constructor.partition(".")

        if first in imports:

            symbol = imports[first]

            if separator:
                symbol += "." + remaining

            if symbol in self.class_symbols:
                return symbol

        for module in self.get_module_names(file_path):

            symbol = f"{module}.{constructor}"

            if symbol in self.class_symbols:
                return symbol

        return None

    # Discover object assignments inside functions
    def get_instance_bindings(self, engine, imports, file_path):

        collector = FunctionCollector()
        collector.visit(engine.tree)

        bindings = {}
        assigned_names = {}
        class_attributes = {}

        path = PurePosixPath(file_path)

        is_test = (
            "tests" in path.parts
            or "test" in path.parts
            or path.name.startswith("test_")
            or path.name.endswith("_test.py")
        )

        setup_methods = {
            "setUp",
            "asyncSetUp",
            "setup_method"
        }

        test_classes = {
            name.rpartition(".")[0]
            for name in collector.functions
            if name.rpartition(".")[2].startswith("test_")
        }

        for function_name, details in collector.functions.items():

            assignments = AssignmentCollector()

            for statement in details["node"].body:
                assignments.visit(statement)

            instances = {}

            assigned_names[function_name] = set(
                assignments.assignments
            )

            class_name, _, method = function_name.rpartition(".")

            is_initializer = (
                method == "__init__"
                or (
                    is_test
                    and class_name in test_classes
                    and method in setup_methods
                )
            )

            for variable, values in assignments.assignments.items():

                symbol = None

                if (
                    len(values) == 1
                    and isinstance(values[0], ast.Call)
                ):

                    constructor = ast.unparse(values[0].func)

                    symbol = self.resolve_constructor(
                        constructor,
                        imports,
                        file_path
                    )

                if symbol:
                    instances[variable] = symbol

                if (
                    class_name
                    and is_initializer
                    and variable.startswith("self.")
                ):

                    class_attributes.setdefault(
                        class_name, {}
                    ).setdefault(
                        variable, set()
                    ).add(symbol)

            bindings[function_name] = instances

        # Inherit only unambiguous instance attributes

        for function_name in bindings:

            class_name, _, method = function_name.rpartition(".")

            if method == "__init__" or method in setup_methods:
                continue

            inherited = {}

            for name, candidates in class_attributes.get(
                class_name, {}
            ).items():

                if (
                    len(candidates) == 1
                    and None not in candidates
                    and name not in assigned_names[function_name]
                ):

                    inherited[name] = next(iter(candidates))

            bindings[function_name] = {
                **inherited,
                **bindings[function_name]
            }

        return bindings


    # Resolve object.method() calls
    def resolve_instance_call(self, target, instances):

        receiver, separator, method = target.rpartition(".")

        if not separator:
            return None

        if receiver not in instances:
            return None

        symbol = f"{instances[receiver]}.{method}"

        matches = self.symbols.get(symbol, set())

        if len(matches) == 1:
            return next(iter(matches))

        return None

    def resolve_chained_constructor_call(
        self,
        target,
        imports,
        file_path
    ):

        if "(" not in target or len(target) > 8192:
            return None

        try:
            expression = ast.parse(
                target,
                mode="eval"
            ).body

        except (SyntaxError, ValueError, RecursionError):
            return None

        if not isinstance(expression, ast.Attribute):
            return None

        receiver = expression.value

        if not isinstance(receiver, ast.Call):
            return None

        if not isinstance(receiver.func, (ast.Name, ast.Attribute)):
            return None

        constructor = ast.unparse(receiver.func)

        symbol = self.resolve_constructor(
            constructor,
            imports,
            file_path
        )

        if symbol is None:
            return None

        matches = self.symbols.get(
            f"{symbol}.{expression.attr}",
            set()
        )

        if len(matches) == 1:
            return next(iter(matches))

        return None


    # Build repository-wide dependency graph
    def build(self, revision):

        self.graph.clear()
        self.symbols.clear()
        self.class_symbols.clear()
        self.file_graphs.clear()
        self.skipped_files.clear()
        self.unresolved_calls.clear()

        self.build_index(revision)

        for file_path, details in self.file_graphs.items():

            engine = details["engine"]
            imports = details["imports"]

            instances = self.get_instance_bindings(
                engine,
                imports,
                file_path
            )

            for call in engine.calls:

                caller = f"{file_path}::{call['caller']}"

                target = call["target"]

                # Resolve same-file calls
                local = engine.resolve_call(call)

                if local is None and target in engine.functions:

                    local = target

                if local is not None:

                    callee = f"{file_path}::{local}"

                else:

                    # Resolve instance-method calls
                    callee = self.resolve_instance_call(
                        target,
                        instances.get(call["caller"], {})
                    )

                    # Resolve ClassName().method() calls
                    if callee is None:

                        callee = self.resolve_chained_constructor_call(
                            target,
                            imports,
                            file_path
                        )

                    # Resolve imported function calls
                    if callee is None:

                        callee = self.resolve_external_call(
                            target,
                            imports
                        )

                    # Connect constructor calls to __init__
                    if callee is None:

                        constructor = self.resolve_constructor(
                            target,
                            imports,
                            file_path
                        )

                        if constructor:

                            matches = self.symbols.get(
                                f"{constructor}.__init__",
                                set()
                            )

                            if len(matches) == 1:

                                callee = next(iter(matches))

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
                        "target": target,
                        "line": call["line"]
                    })

        # Connect test methods to their lifecycle hooks
        for file_path, details in self.file_graphs.items():

            path = PurePosixPath(file_path)

            is_test = (
                "tests" in path.parts
                or "test" in path.parts
                or path.name.startswith("test_")
                or path.name.endswith("_test.py")
            )

            if not is_test:
                continue

            engine = details["engine"]

            class_names = {
                node.name
                for node in engine.tree.body
                if isinstance(node, ast.ClassDef)
            }

            for name in engine.functions:

                class_name, _, method = name.rpartition(".")

                if (
                    class_name not in class_names
                    or not method.startswith("test_")
                ):
                    continue

                test_id = f"{file_path}::{name}"

                lifecycle_methods = [
                    "setUp",
                    "asyncSetUp",
                    "tearDown",
                    "asyncTearDown",
                    "setUpClass",
                    "tearDownClass",
                    "setup_method",
                    "teardown_method",
                    "setup_class",
                    "teardown_class"
                ]

                for lifecycle in lifecycle_methods:

                    hook_id = (
                        f"{file_path}::{class_name}.{lifecycle}"
                    )

                    if (
                        hook_id in self.graph
                        and not self.graph.has_edge(test_id, hook_id)
                    ):

                        self.graph.add_edge(
                            test_id,
                            hook_id,
                            call_count=0,
                            lines=[],
                            relation="test_lifecycle"
                        )

        return self.graph