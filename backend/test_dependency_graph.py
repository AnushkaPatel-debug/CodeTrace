import unittest

from app.services.dependency_graph import DependencyGraph


class TestDependencyGraph(unittest.TestCase):

    def test_direct_dependency(self):

        source = """
def payment():
    pass

def checkout():
    payment()
"""

        graph = DependencyGraph(source).build()

        self.assertTrue(
            graph.has_edge("checkout", "payment")
        )

    def test_class_methods(self):

        source = """
class Payment:

    def validate(self):
        pass

    def process(self):
        self.validate()
"""

        graph = DependencyGraph(source).build()

        self.assertTrue(
            graph.has_edge(
                "Payment.process",
                "Payment.validate"
            )
        )

    def test_duplicate_method_names(self):

        source = """
class Payment:

    def process(self):
        pass

class Order:

    def process(self):
        pass
"""

        graph = DependencyGraph(source).build()

        self.assertEqual(graph.number_of_nodes(), 2)

        self.assertIn("Payment.process", graph.nodes)
        self.assertIn("Order.process", graph.nodes)

    def test_nested_functions(self):

        source = """
def outer():

    def inner():
        pass

    inner()
"""

        graph = DependencyGraph(source).build()

        self.assertTrue(
            graph.has_edge("outer", "outer.inner")
        )

    def test_recursion(self):

        source = """
def factorial(n):

    if n == 0:
        return 1

    return n * factorial(n - 1)
"""

        graph = DependencyGraph(source).build()

        self.assertTrue(
            graph.has_edge("factorial", "factorial")
        )

    def test_repeated_calls(self):

        source = """
def payment():
    pass

def checkout():
    payment()
    payment()
    payment()
"""

        graph = DependencyGraph(source).build()

        self.assertEqual(
            graph["checkout"]["payment"]["call_count"],
            3
        )

        self.assertEqual(graph.number_of_edges(), 1)

    def test_async_functions(self):

        source = """
async def fetch_data():
    pass

async def process():
    await fetch_data()
"""

        graph = DependencyGraph(source).build()

        self.assertTrue(
            graph.has_edge("process", "fetch_data")
        )

    def test_unresolved_calls(self):

        source = """
def display():
    print("Hello")
"""

        result = DependencyGraph(source).analyze()

        self.assertEqual(
            result["summary"]["unresolved_calls"],
            1
        )

        self.assertEqual(
            result["unresolved_calls"][0]["target"],
            "print"
        )

    def test_invalid_syntax(self):

        with self.assertRaises(SyntaxError):

            DependencyGraph("def payment()")

    def test_empty_graph(self):

        graph = DependencyGraph("# No functions").build()

        self.assertEqual(graph.number_of_nodes(), 0)
        self.assertEqual(graph.number_of_edges(), 0)


if __name__ == "__main__":
    unittest.main()