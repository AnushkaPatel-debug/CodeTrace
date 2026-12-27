import json
import tempfile
import subprocess
import unittest

from pathlib import Path

from app.services.javascript_collector import (
    JavaScriptFunctionCollector
)
from app.services.repository_analysis import RepositoryAnalyzer
from app.services.repository_report import RepositoryReport


class TestJavaScriptCollector(unittest.TestCase):

    def setUp(self):

        self.collector = JavaScriptFunctionCollector()

    def test_collect_javascript_functions(self):

        functions = self.collector.collect(
            """
            function add(a, b) { return a + b; }
            const double = n => n * 2;
            """,
            "math.js"
        )

        self.assertEqual(
            set(functions),
            {"add", "double"}
        )

    def test_collect_typescript_component(self):

        functions = self.collector.collect(
            'const App = () => <div>Hello</div>;',
            "App.tsx"
        )

        self.assertEqual(
            functions["App"]["language"],
            "typescript"
        )

    def test_comments_do_not_change_fingerprint(self):

        before = self.collector.collect(
            "function add() { return 1; }",
            "math.js"
        )

        after = self.collector.collect(
            "function add() { /* comment */ return 1; }",
            "math.js"
        )

        self.assertEqual(
            before["add"]["fingerprint"],
            after["add"]["fingerprint"]
        )

    def test_invalid_source_rejected(self):

        with self.assertRaises(ValueError):

            self.collector.collect(
                "const = ;",
                "invalid.js"
            )


class TestMultilanguageAnalysis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        directory = tempfile.TemporaryDirectory()

        cls.addClassCleanup(directory.cleanup)

        repo = Path(directory.name)

        def git(*args):

            return subprocess.check_output(
                [
                    "git", "-C", str(repo),
                    "-c", "user.name=CodeTrace Test",
                    "-c", "user.email=test@example.com",
                    "-c", "commit.gpgsign=false",
                    "-c", "core.hooksPath=/dev/null",
                    *args
                ],
                text=True
            ).strip()

        git("init", "-q")

        (repo / "calc.py").write_text("""
def increment(value):
    return value + 1

def total(value):
    return increment(value)
""")

        (repo / "math.ts").write_text("""
export function add(a: number, b: number) {
    return a + b;
}

export function stable(value: number) {
    return value;
}

export function removed() {
    return 1;
}
""")

        (repo / "Button.jsx").write_text("""
const Button = ({ label }) => <button>{label}</button>;

export default Button;
""")

        (repo / "App.tsx").write_text("""
import Button from "./Button";
import { add as compute } from "./math";

export default function App() {
    return <Button label={compute(1, 2)} />;
}
""")

        (repo / "Root.jsx").write_text("""
import App from "./App";

export function Root() {
    return <App />;
}
""")

        (repo / "shadow.js").write_text("""
import { add } from "./math";

function check(add) {
    return add(1, 2);
}
""")

        (repo / "math.test.ts").write_text("""
import { test, expect } from "vitest";
import { add, stable } from "./math";

test("adds values", () => {
    expect(add(1, 2)).toBe(3);
});

test("stable function", () => {
    expect(stable(1)).toBe(1);
});

test("review changed test", () => {
    expect(stable(2)).toBe(2);
});
""")

        git("add", ".")
        git("commit", "-qm", "Base version")

        base = git("rev-parse", "HEAD")

        (repo / "calc.py").write_text("""
def increment(value):
    return value + 2

def total(value):
    return increment(value)
""")

        (repo / "math.ts").write_text("""
export function add(a: number, b: number) {
    return a + b + 1;
}

export function stable(value: number) {
    return value;
}

export function added() {
    return 2;
}
""")

        test_file = repo / "math.test.ts"

        test_file.write_text(
            test_file.read_text().replace(
                "stable(2)).toBe(2)",
                "stable(3)).toBe(3)"
            )
        )

        git("add", ".")
        git("commit", "-qm", "Target version")

        target = git("rev-parse", "HEAD")

        analyzer = RepositoryAnalyzer(
            str(repo),
            base,
            target
        )

        engine = RepositoryReport(analyzer)

        cls.report = engine.generate_report()

        cls.graph = engine.impact_engine.new_graph

    def test_added_function(self):

        self.assertIn(
            "math.ts::added",
            self.report["added"]
        )

    def test_deleted_function(self):

        self.assertIn(
            "math.ts::removed",
            self.report["deleted"]
        )

    def test_modified_functions(self):

        self.assertEqual(
            set(self.report["modified"]),
            {
                "math.ts::add",
                "calc.py::increment"
            }
        )

    def test_cross_file_alias(self):

        self.assertTrue(
            self.graph.has_edge(
                "App.tsx::App",
                "math.ts::add"
            )
        )

    def test_jsx_render_dependency(self):

        self.assertEqual(
            self.graph[
                "App.tsx::App"
            ][
                "Button.jsx::Button"
            ]["render_count"],
            1
        )

    def test_shadowed_import_not_resolved(self):

        self.assertFalse(
            self.graph.has_edge(
                "shadow.js::check",
                "math.ts::add"
            )
        )

    def test_indirect_impact(self):

        affected = {
            item["function"]: item["distance"]
            for item in self.report["affected_functions"]
        }

        self.assertEqual(
            affected["Root.jsx::Root"],
            2
        )

    def test_test_priorities(self):

        testing = self.report["test_recommendations"]

        priorities = {
            item["test_name"]: item["priority"]
            for item in testing["recommended_tests"]
        }

        self.assertEqual(
            testing["summary"]["total_tests"], 3
        )

        self.assertEqual(
            testing["summary"]["recommended_tests"], 2
        )

        self.assertEqual(
            priorities["math.test.ts::test: adds values"],
            "CRITICAL"
        )

        self.assertEqual(
            priorities["math.test.ts::test: review changed test"],
            "HIGH"
        )

    def test_tests_excluded_from_production(self):

        nodes = self.report["dependency_graph"]["new"]["nodes"]

        self.assertFalse(
            any(
                node["file_path"].endswith(".test.ts")
                for node in nodes
            )
        )

        self.assertEqual(
            self.report["summary"]["total_functions"],
            10
        )

    def test_json_serialization(self):

        json.dumps(self.report)

        self.assertEqual(
            set(
                self.report["analysis_coverage"]
                ["analyzed_languages"]
            ),
            {"python", "javascript", "typescript"}
        )


if __name__ == "__main__":

    unittest.main()