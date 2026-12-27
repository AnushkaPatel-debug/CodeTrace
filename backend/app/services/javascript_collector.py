import hashlib

from pathlib import PurePosixPath

from tree_sitter import Language, Parser

import tree_sitter_javascript as javascript
import tree_sitter_typescript as typescript


JS_LANGUAGE = Language(javascript.language())

TS_LANGUAGE = Language(
    typescript.language_typescript()
)

TSX_LANGUAGE = Language(
    typescript.language_tsx()
)


class JavaScriptFunctionCollector:

    MAX_SOURCE_BYTES = 512 * 1024
    MAX_FUNCTIONS = 2000
    MAX_FINGERPRINT_NODES = 200000

    FUNCTION_DECLARATIONS = {
        "function_declaration",
        "generator_function_declaration"
    }

    FUNCTION_EXPRESSIONS = {
        "arrow_function",
        "function_expression",
        "generator_function"
    }

    CLASS_DECLARATIONS = {
        "class_declaration",
        "abstract_class_declaration"
    }

    def get_language(self, file_path):

        extension = PurePosixPath(file_path).suffix.lower()

        if extension in (".js", ".jsx", ".mjs", ".cjs"):
            return JS_LANGUAGE, "javascript"

        if extension in (".ts", ".mts", ".cts"):
            return TS_LANGUAGE, "typescript"

        if extension == ".tsx":
            return TSX_LANGUAGE, "typescript"

        raise ValueError(
            "Unsupported JavaScript or TypeScript file."
        )

    def collect(self, source, file_path):

        if isinstance(source, str):
            source = source.encode("utf-8")

        if len(source) > self.MAX_SOURCE_BYTES:
            raise ValueError("Source file is too large.")

        # Reject invalid source encoding

        source.decode("utf-8")

        language, language_name = self.get_language(
            file_path
        )

        parser = Parser(language)

        tree = parser.parse(source)

        if tree.root_node.has_error:
            raise ValueError("Source contains syntax errors.")

        functions = {}

        fingerprint_nodes = 0

        def text(node):

            return source[
                node.start_byte:node.end_byte
            ].decode("utf-8")

        # Structural fingerprint, excluding comments

        def fingerprint(node):

            nonlocal fingerprint_nodes

            digest = hashlib.sha256()

            stack = [node]

            while stack:

                current = stack.pop()

                if current.type == "comment":
                    continue

                fingerprint_nodes += 1

                if (
                    fingerprint_nodes
                    > self.MAX_FINGERPRINT_NODES
                ):

                    raise ValueError(
                        "Syntax fingerprint limit exceeded."
                    )

                children = [
                    child
                    for child in current.children
                    if child.type != "comment"
                ]

                digest.update(
                    current.type.encode("utf-8")
                )

                digest.update(b":")

                digest.update(
                    str(len(children)).encode("utf-8")
                )

                digest.update(b"\0")

                if current.child_count == 0:

                    value = source[
                        current.start_byte:current.end_byte
                    ]

                    digest.update(
                        len(value).to_bytes(8, "big")
                    )

                    digest.update(value)

                stack.extend(reversed(children))

            return digest.hexdigest()

        # Register named functions

        def register(
            name,
            node,
            scope,
            kind,
            fingerprint_node=None
        ):

            qualified_name = ".".join(
                [*scope, name]
            )

            if qualified_name in functions:

                raise ValueError(
                    f"Ambiguous function name: {qualified_name}"
                )

            if len(functions) >= self.MAX_FUNCTIONS:

                raise ValueError(
                    "Function collection limit exceeded."
                )

            body = node.child_by_field_name("body")

            indexed_node = fingerprint_node or node

            functions[qualified_name] = {
                "name": name,
                "qualified_name": qualified_name,
                "kind": kind,
                "language": language_name,
                "start_line": node.start_point.row + 1,
                "end_line": node.end_point.row + 1,
                "start_byte": node.start_byte,
                "end_byte": node.end_byte,
                "fingerprint": fingerprint(indexed_node)
            }

            if body is not None:

                visit(
                    body,
                    (*scope, name)
                )

        # Walk the syntax tree

        def visit(node, scope=()):

            # Named function declarations

            if node.type in self.FUNCTION_DECLARATIONS:

                name = node.child_by_field_name("name")

                if name is not None:

                    register(
                        text(name),
                        node,
                        scope,
                        "function"
                    )

                return

            # Variable-assigned functions and arrow functions

            if node.type == "variable_declarator":

                name = node.child_by_field_name("name")
                value = node.child_by_field_name("value")

                if (
                    name is not None
                    and name.type == "identifier"
                    and value is not None
                    and value.type in self.FUNCTION_EXPRESSIONS
                ):

                    register(
                        text(name),
                        value,
                        scope,
                        value.type,
                        fingerprint_node=node
                    )

                    return

            # Classes

            if node.type in self.CLASS_DECLARATIONS:

                name = node.child_by_field_name("name")
                body = node.child_by_field_name("body")

                if name is not None and body is not None:

                    visit(
                        body,
                        (*scope, text(name))
                    )

                return

            # Class methods

            if node.type == "method_definition":

                name = node.child_by_field_name("name")

                if (
                    scope
                    and node.parent is not None
                    and node.parent.type == "class_body"
                    and name is not None
                    and name.type in (
                        "property_identifier",
                        "identifier",
                        "private_property_identifier"
                    )
                ):

                    method_name = text(name)

                    method_scope = scope

                    if any(
                        child.type == "static"
                        for child in node.children
                    ):

                        method_scope = (*scope, "static")

                    if any(
                        child.type == "get"
                        for child in node.children
                    ):

                        method_name = f"get:{method_name}"

                    elif any(
                        child.type == "set"
                        for child in node.children
                    ):

                        method_name = f"set:{method_name}"

                    register(
                        method_name,
                        node,
                        method_scope,
                        "method"
                    )

                return

            # Avoid inventing names for anonymous callbacks

            if node.type in self.FUNCTION_EXPRESSIONS:
                return

            for child in node.named_children:
                visit(child, scope)

        visit(tree.root_node)

        return functions