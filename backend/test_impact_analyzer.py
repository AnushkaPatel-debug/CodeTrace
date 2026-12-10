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

    def test_impact_classification(self):

        # Create a chain of function dependencies
        source = """
def a():
    pass

def b():
    a()

def c():
    b()
"""
        engine = ImpactAnalyzer(source)
        result = engine.classify_impact("a")

        # Verify direct and indirect impact separately
        self.assertEqual(result["direct_impact"],
                         [{"function": "b", "distance": 1}])

        self.assertEqual(result["indirect_impact"],
                         [{"function": "c", "distance": 2}])
        

    def test_impact_paths(self):

        # Create a three-function dependency chain
        source = """
def a():
    pass

def b():
    a()

def c():
    b()
"""
        engine = ImpactAnalyzer(source)
        result = engine.find_impact_paths("a")

        # Verify the complete propagation paths
        self.assertEqual(result["b"], ["a", "b"])
        self.assertEqual(result["c"], ["a", "b", "c"])


    def test_impact_percentage(self):

        # Two out of three functions are affected
        source = """
def a():
    pass

def b():
    a()

def c():
    b()
"""
        engine = ImpactAnalyzer(source)

        # Verify percentage calculation and rounding
        self.assertEqual(
            engine.calculate_impact_percentage("a"),
            66.67
        )

    def test_zero_impact_percentage(self):

        # Create a function with no dependent functions
        engine = ImpactAnalyzer("def a(): pass")

        # Verify that no dependencies means zero impact
        self.assertEqual(
            engine.calculate_impact_percentage("a"),
            0.0
        )
    def test_multiple_changes(self):

        # Create a chain of dependent functions
        source = """
def a():
    pass

def b():
    a()

def c():
    b()

def d():
    c()
"""
        engine = ImpactAnalyzer(source)

        # Analyze two modified functions together
        result = engine.analyze_multiple_changes(["a", "b"])

        # Verify affected functions and shortest distances
        self.assertEqual(result, [
            {"function": "c", "distance": 1},
            {"function": "d", "distance": 2}
        ])
    def test_duplicate_changes(self):

        source = """
def a():
    pass

def b():
    a()
"""
        engine = ImpactAnalyzer(source)

        # Supply the same modified function twice
        result = engine.analyze_multiple_changes(["a", "a"])

        # Verify that affected functions are not duplicated
        self.assertEqual(result, [
            {"function": "b", "distance": 1}
        ])

    def test_circular_impact_paths(self):

        # Create a circular dependency
        source = """
def a():
    b()

def b():
    a()
"""
        engine = ImpactAnalyzer(source)

        # Verify that BFS terminates despite the cycle
        self.assertEqual(
            engine.find_impact_paths("a"),
            {"b": ["a", "b"]}
        )

    def test_generate_report(self):

        source = """
def a():
    pass

def b():
    a()

def c():
    b()
"""
        engine = ImpactAnalyzer(source)

        # Generate the complete impact report
        report = engine.generate_report("a")

        # Verify all summary metrics
        self.assertEqual(report["changed_function"], "a")
        self.assertEqual(report["summary"], {
            "total_functions": 3,
            "total_affected": 2,
            "direct_impact_count": 1,
            "indirect_impact_count": 1,
            "impact_percentage": 66.67
        })

        # Verify propagation path
        self.assertEqual(
            report["propagation_paths"]["c"],
            ["a", "b", "c"]
        )