import unittest
from app.services.impact_analyzer import ImpactAnalyzer


class TestImpactAnalyzer(unittest.TestCase):

    def test_direct_impact(self):
        source = """
def payment():
    pass

def checkout():
    payment()
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("payment"),
            [{"function": "checkout", "distance": 1}]
        )

    def test_indirect_impact(self):
        source = """
def payment():
    pass

def checkout():
    payment()

def order():
    checkout()
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("payment"),
            [
                {"function": "checkout", "distance": 1},
                {"function": "order", "distance": 2}
            ]
        )

    def test_no_impact(self):
        engine = ImpactAnalyzer("def payment(): pass")

        self.assertEqual(
            engine.find_affected("payment"), []
        
        )
        
    def test_invalid_function(self):
        engine = ImpactAnalyzer("def payment(): pass")

        with self.assertRaises(ValueError):
            engine.find_affected("unknown")

    def test_circular_dependency(self):
        source = """
def a():
    b()

def b():
    a()
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("a"),
            [{"function": "b", "distance": 1}]
        )

    def test_recursive_function(self):
        source = """
def payment():
    payment()
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("payment"), []
        )

    def test_multiple_paths(self):
        source = """
def a():
    pass

def b():
    a()

def c():
    a()
    b()
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("a"),
            [
                {"function": "b", "distance": 1},
                {"function": "c", "distance": 1}
            ]
        )

    def test_disconnected_function(self):
        source = """
def payment():
    pass

def checkout():
    payment()

def send_email():
    pass
"""
        engine = ImpactAnalyzer(source)

        self.assertEqual(
            engine.find_affected("payment"),
            [{"function": "checkout", "distance": 1}]
        )