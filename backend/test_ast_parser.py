import unittest
from app.services.ast_parser import ASTParser


class TestASTParser(unittest.TestCase):

    def test_function_extraction(self):
        parser = ASTParser("def add(a, b): return a + b")
        result = parser.analyze()

        self.assertEqual(len(result["functions"]), 1)
        self.assertEqual(result["functions"][0]["name"], "add")

    def test_class_extraction(self):
        parser = ASTParser("class Calculator: pass")

        self.assertEqual(len(parser.extract_classes()), 1)

    def test_import_extraction(self):
        parser = ASTParser("import os\nimport requests")

        self.assertEqual(len(parser.extract_imports()), 2)

    def test_call_extraction(self):
        parser = ASTParser("print('Hello')")

        self.assertEqual(len(parser.extract_calls()), 1)

    def test_invalid_syntax(self):
        with self.assertRaises(SyntaxError):
            ASTParser("def add(a,b)")


if __name__ == "__main__":
    unittest.main()
    