import hashlib
import posixpath

import networkx as nx

from pathlib import PurePosixPath
from tree_sitter import Parser

from app.services.javascript_collector import (
    JavaScriptFunctionCollector
)


class JavaScriptRepositoryGraph:

    MAX_FILES = 500
    MAX_SOURCE_BYTES = 12 * 1024 * 1024
    MAX_FUNCTIONS = 5000
    MAX_CALLS_PER_FILE = 5000

    EXCLUDED_DIRECTORIES = {
        "node_modules", "dist", "build",
        "vendor", "coverage", ".venv",
        "venv", "__pycache__"
    }

    def __init__(self, analyzer):

        self.analyzer = analyzer
        self.collector = JavaScriptFunctionCollector()

        self.graph = nx.DiGraph()
        self.file_graphs = {}
        self.skipped_files = []
        self.unresolved_calls = []

    @staticmethod
    def is_test_file(file_path):

        path = PurePosixPath(file_path)

        return (
            any(
                part in ("test", "tests", "__tests__", "__mocks__")
                for part in path.parts
            )
            or path.stem.endswith((".test", ".spec"))
            or path.name.startswith("test_")
        )

    # Discover inline Jest and Vitest test callbacks
    def add_test_cases(
        self,
        tree,
        source,
        file_path,
        functions,
        ranges,
        imports,
        local_functions
    ):

        if not self.is_test_file(file_path):
            return

        _, language = self.collector.get_language(file_path)

        def text(node):

            return source[
                node.start_byte:node.end_byte
            ].decode("utf-8")

        stack = [tree.root_node]

        while stack:

            node = stack.pop()

            stack.extend(reversed(node.named_children))

            if node.type != "call_expression":
                continue

            target = node.child_by_field_name("function")

            if target is None or target.type != "identifier":
                continue

            name = text(target)

            if name in local_functions:
                continue

            if name in imports:

                module, imported_name = imports[name]

                if (
                    module not in ("vitest", "@jest/globals")
                    or imported_name not in ("test", "it")
                ):
                    continue

            elif name not in ("test", "it"):

                continue

            arguments = node.child_by_field_name("arguments")

            if arguments is None:
                continue

            args = [
                child for child in arguments.named_children
                if child.type != "comment"
            ]

            if len(args) < 2:
                continue

            title_node, callback = args[:2]

            if title_node.type != "string":
                continue

            if callback.type not in self.collector.FUNCTION_EXPRESSIONS:
                continue

            location = (
                callback.start_byte,
                callback.end_byte
            )

            if location in ranges:
                continue

            title = " ".join(
                text(title_node)[1:-1].split()
            ).replace("::", ":")[:160]

            base_name = f"test: {title}"

            qualified_name = base_name
            suffix = 2

            while qualified_name in functions:

                qualified_name = f"{base_name} #{suffix}"
                suffix += 1

            if len(functions) >= self.collector.MAX_FUNCTIONS:

                raise ValueError(
                    "Function and test collection limit exceeded."
                )

            fingerprint = hashlib.sha256(
                source[node.start_byte:node.end_byte]
            ).hexdigest()

            functions[qualified_name] = {
                "name": qualified_name,
                "qualified_name": qualified_name,
                "kind": "test_case",
                "language": language,
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
                "start_byte": callback.start_byte,
                "end_byte": callback.end_byte,
                "fingerprint": fingerprint
            }

            ranges[location] = qualified_name

    # Parse a JavaScript or TypeScript source file
    def parse_file(self, source, file_path):

        functions = self.collector.collect(
            source,
            file_path
        )

        language, _ = self.collector.get_language(
            file_path
        )

        tree = Parser(language).parse(source)

        def text(node):

            return source[
                node.start_byte:node.end_byte
            ].decode("utf-8")

        ranges = {
            (details["start_byte"], details["end_byte"]): name
            for name, details in functions.items()
        }

        local_functions = {}
        exports = {}
        imports = {}
        module_ranges = set()

        # Index module-level functions and named exports
        for statement in tree.root_node.named_children:

            exported = statement.type == "export_statement"

            declaration = (
                statement.child_by_field_name("declaration")
                if exported else statement
            )

            if declaration is None:
                continue

            if declaration.type in (
                "lexical_declaration",
                "variable_declaration"
            ):

                candidates = [
                    node.child_by_field_name("value")
                    for node in declaration.named_children
                    if node.type == "variable_declarator"
                ]

            else:

                candidates = [declaration]

            for node in candidates:

                if node is None:
                    continue

                location = (
                    node.start_byte,
                    node.end_byte
                )

                name = ranges.get(location)

                if name is None:
                    continue

                module_ranges.add(location)

                local_functions[name] = (
                    f"{file_path}::{name}"
                )

                is_default = any(
                    child.type == "default"
                    for child in statement.children
                )

                if exported:

                    export_name = "default" if is_default else name

                    exports[export_name] = local_functions[name]

        # Resolve local export aliases and default exports
        for statement in tree.root_node.named_children:

            if statement.type != "export_statement":
                continue

            if statement.child_by_field_name("source") is not None:
                continue

            is_default = any(
                child.type == "default"
                for child in statement.children
            )

            if is_default:

                value = statement.child_by_field_name("value")

                if value is None:

                    value = next(
                        (
                            child
                            for child in statement.named_children
                            if child.type == "identifier"
                        ),
                        None
                    )

                if value is not None and value.type == "identifier":

                    name = text(value)

                    if name in local_functions:

                        exports["default"] = local_functions[name]

            for clause in statement.named_children:

                if clause.type != "export_clause":
                    continue

                for specifier in clause.named_children:

                    if specifier.type != "export_specifier":
                        continue

                    name = specifier.child_by_field_name("name")
                    alias = specifier.child_by_field_name("alias")

                    if name is None:
                        continue

                    local_name = text(name)

                    export_name = text(
                        alias if alias is not None else name
                    )

                    if local_name in local_functions:

                        exports[export_name] = local_functions[
                            local_name
                        ]

        # Collect named imports and aliases
        for statement in tree.root_node.named_children:

            if statement.type != "import_statement":
                continue

            if any(
                child.type == "type"
                for child in statement.children
            ):
                continue

            source_node = statement.child_by_field_name(
                "source"
            )

            if source_node is None:
                continue

            module = text(source_node)[1:-1]

            if "\\" in module:
                continue

            for clause in statement.named_children:

                if clause.type != "import_clause":
                    continue

                for group in clause.named_children:

                    if group.type == "identifier":

                        imports[text(group)] = (
                            module,
                            "default"
                        )

                        continue

                    if group.type != "named_imports":
                        continue

                    for specifier in group.named_children:

                        if specifier.type != "import_specifier":
                            continue

                        if any(
                            child.type == "type"
                            for child in specifier.children
                        ):
                            continue

                        name = specifier.child_by_field_name(
                            "name"
                        )

                        alias = specifier.child_by_field_name(
                            "alias"
                        )

                        if name is None:
                            continue

                        local_name = text(
                            alias if alias is not None else name
                        )

                        imports[local_name] = (
                            module,
                            text(name)
                        )

        self.add_test_cases(
            tree,
            source,
            file_path,
            functions,
            ranges,
            imports,
            local_functions
        )

        calls = []
        shadowed = set()

        function_types = (
            self.collector.FUNCTION_DECLARATIONS
            | self.collector.FUNCTION_EXPRESSIONS
            | {"method_definition"}
        )

        # Conservatively identify potentially shadowed names
        def block_names(node):

            if node is None:
                return

            pending = [node]

            while pending:

                current = pending.pop()

                if current.type in (
                    "identifier",
                    "shorthand_property_identifier_pattern",
                    "type_identifier"
                ):

                    shadowed.add(text(current))

                pending.extend(current.named_children)

        # Walk the syntax tree and collect calls
        stack = [(tree.root_node, None)]

        while stack:

            node, caller = stack.pop()

            location = (
                node.start_byte,
                node.end_byte
            )

            if node.type in function_types:

                # Avoid attributing anonymous callbacks
                # to unrelated named functions.
                caller = ranges.get(location)

                block_names(
                    node.child_by_field_name("parameters")
                )

                block_names(
                    node.child_by_field_name("parameter")
                )

                if (
                    location not in module_ranges
                    and node.type != "method_definition"
                ):

                    block_names(
                        node.child_by_field_name("name")
                    )

            if node.type == "variable_declarator":

                value = node.child_by_field_name("value")

                value_location = (
                    (value.start_byte, value.end_byte)
                    if value is not None else None
                )

                if value_location not in module_ranges:

                    block_names(
                        node.child_by_field_name("name")
                    )

            if node.type in (
                "class_declaration",
                "abstract_class_declaration",
                "class"
            ):

                block_names(
                    node.child_by_field_name("name")
                )

            if node.type == "catch_clause":

                block_names(
                    node.child_by_field_name("parameter")
                )

            target = None
            relation = "call"

            if caller and node.type == "call_expression":

                target = node.child_by_field_name("function")

            elif caller and node.type in (
                "jsx_opening_element",
                "jsx_self_closing_element"
            ):

                name = node.child_by_field_name("name")

                if (
                    name is not None
                    and name.type in ("identifier", "jsx_identifier")
                    and text(name)[:1].isupper()
                ):

                    target = name
                    relation = "jsx_render"

            if target is not None:

                if len(calls) >= self.MAX_CALLS_PER_FILE:

                    raise ValueError(
                        "Call analysis limit exceeded."
                    )

                calls.append({
                    "caller": f"{file_path}::{caller}",
                    "target": text(target)[:250],
                    "simple": target.type in (
                        "identifier",
                        "jsx_identifier"
                    ),
                    "line": node.start_point.row + 1,
                    "relation": relation
                })

            stack.extend(
                (child, caller)
                for child in reversed(node.named_children)
            )

        return {
            "functions": functions,
            "local_functions": local_functions,
            "exports": exports,
            "imports": imports,
            "shadowed": shadowed,
            "calls": calls
        }

    # Resolve relative module imports inside the repository
    def resolve_module(self, file_path, module):

        if not module.startswith(("./", "../")):
            return None

        path = posixpath.normpath(
            posixpath.join(
                posixpath.dirname(file_path),
                module
            )
        )

        if (
            path == ".."
            or path.startswith("../")
            or path.startswith("/")
        ):
            return None

        if path in self.file_graphs:
            return path

        candidates = []

        for extension in self.analyzer.JAVASCRIPT_EXTENSIONS:

            candidates.append(path + extension)

            candidates.append(
                posixpath.join(
                    path,
                    "index" + extension
                )
            )

        matches = {
            candidate
            for candidate in candidates
            if candidate in self.file_graphs
        }

        if len(matches) == 1:

            return next(iter(matches))

        return None

    # Resolve local and imported function calls
    def resolve_call(self, file_path, details, call):

        target = call["target"]

        if not call["simple"]:
            return None

        if target in details["shadowed"]:
            return None

        if target in details["local_functions"]:

            return details["local_functions"][target]

        if target not in details["imports"]:
            return None

        module, imported_name = details["imports"][target]

        imported_file = self.resolve_module(
            file_path,
            module
        )

        if imported_file is None:
            return None

        return self.file_graphs[
            imported_file
        ]["exports"].get(imported_name)

    # Build repository-wide dependency graph
    def build(self, revision):

        self.graph.clear()
        self.file_graphs.clear()
        self.skipped_files.clear()
        self.unresolved_calls.clear()

        total_bytes = 0
        files_seen = 0

        # Phase 1: Index functions across files
        for file in self.analyzer.get_javascript_files(
            revision
        ):

            file_path = file["file_path"]

            if any(
                part in self.EXCLUDED_DIRECTORIES
                for part in PurePosixPath(file_path).parts
            ):

                self.skipped_files.append({
                    "file_path": file_path,
                    "reason": "Excluded directory."
                })

                continue

            try:

                files_seen += 1

                if files_seen > self.MAX_FILES:

                    raise ValueError(
                        "Repository file limit exceeded."
                    )

                if total_bytes >= self.MAX_SOURCE_BYTES:

                    raise ValueError(
                        "Repository source limit exceeded."
                    )

                source = self.analyzer.read_source_blob(
                    file["object_id"]
                )

                total_bytes += len(source)

                if total_bytes > self.MAX_SOURCE_BYTES:

                    raise ValueError(
                        "Repository source limit exceeded."
                    )

                details = self.parse_file(
                    source,
                    file_path
                )

                if (
                    self.graph.number_of_nodes()
                    + len(details["functions"])
                    > self.MAX_FUNCTIONS
                ):

                    raise ValueError(
                        "Repository function limit exceeded."
                    )

                self.file_graphs[file_path] = details

                for name, function in details[
                    "functions"
                ].items():

                    self.graph.add_node(
                        f"{file_path}::{name}",
                        file_path=file_path,
                        **function
                    )

            except (
                ValueError,
                SyntaxError,
                RecursionError
            ) as error:

                self.skipped_files.append({
                    "file_path": file_path,
                    "reason": str(error)
                })

        # Phase 2: Resolve dependency connections
        for file_path, details in self.file_graphs.items():

            for call in details["calls"]:

                caller = call["caller"]

                callee = self.resolve_call(
                    file_path,
                    details,
                    call
                )

                if callee is None:

                    self.unresolved_calls.append({
                        "caller": caller,
                        "target": call["target"],
                        "line": call["line"],
                        "relation": call["relation"]
                    })

                    continue

                if self.graph.has_edge(caller, callee):

                    edge = self.graph[caller][callee]

                    edge["call_count"] += int(
                        call["relation"] == "call"
                    )

                    edge["render_count"] += int(
                        call["relation"] == "jsx_render"
                    )

                    edge["lines"].append(call["line"])

                    if edge["relation"] != call["relation"]:

                        edge["relation"] = "mixed"

                else:

                    self.graph.add_edge(
                        caller,
                        callee,
                        call_count=int(
                            call["relation"] == "call"
                        ),
                        render_count=int(
                            call["relation"] == "jsx_render"
                        ),
                        relation=call["relation"],
                        lines=[call["line"]]
                    )

        return self.graph