import unittest

from app.services.risk_analyzer import RiskAnalyzer


class TestRiskAnalyzer(unittest.TestCase):

    def setUp(self):

        # Create a fresh engine before every test
        self.engine = RiskAnalyzer()

    def test_total_weights(self):

        # All weights must add up to 1
        total = sum(self.engine.weights.values())

        self.assertAlmostEqual(total, 1.0)

    def test_low_risk(self):

        # Test LOW risk classification
        self.assertEqual(
            self.engine.classify_risk(20), "LOW"
        )

    def test_medium_risk(self):

        # Test MEDIUM risk classification
        self.assertEqual(
            self.engine.classify_risk(45), "MEDIUM"
        )

    def test_high_risk(self):

        # Test HIGH risk classification
        self.assertEqual(
            self.engine.classify_risk(70), "HIGH"
        )

    def test_critical_risk(self):

        # Test CRITICAL risk classification
        self.assertEqual(
            self.engine.classify_risk(90), "CRITICAL"
        )


    def test_risk_boundaries(self):

        # Verify exact classification boundaries
        self.assertEqual(
            self.engine.classify_risk(0), "LOW"
        )

        self.assertEqual(
            self.engine.classify_risk(30), "MEDIUM"
        )

        self.assertEqual(
            self.engine.classify_risk(60), "HIGH"
        )

        self.assertEqual(
            self.engine.classify_risk(80), "CRITICAL"
        )

        self.assertEqual(
            self.engine.classify_risk(100), "CRITICAL"
        )

    def test_invalid_risk_score(self):

        # Negative scores must raise an error
        with self.assertRaises(ValueError):
            self.engine.classify_risk(-1)

        # Scores above 100 must raise an error
        with self.assertRaises(ValueError):
            self.engine.classify_risk(101)


    def test_affected_score(self):

        # 6 out of 10 functions are affected
        self.assertEqual(
            self.engine.calculate_affected_score(6, 10),
            60.0
        )

    def test_direct_score(self):

        # 2 out of 4 affected functions are direct
        self.assertEqual(
            self.engine.calculate_direct_score(2, 4),
            50.0
        )

    def test_severity_score(self):

        # 2 added, 3 modified and 1 deleted
        self.assertEqual(
            self.engine.calculate_severity_score(2, 3, 1),
            61.67
        )

    def test_depth_score(self):

        # Normal propagation distance
        self.assertEqual(
            self.engine.calculate_depth_score(3),
            60.0
        )

        # Verify maximum score capping
        self.assertEqual(
            self.engine.calculate_depth_score(8),
            100.0
        )

    def test_changed_score(self):

        # 6 out of 20 functions are changed
        self.assertEqual(
            self.engine.calculate_changed_score(6, 20),
            30.0
        )

    def test_complete_risk_calculation(self):

        # Generate a complete risk report
        result = self.engine.calculate_risk(
            total_functions=20,
            affected_count=10,
            direct_count=4,
            added=1,
            modified=2,
            deleted=1,
            max_distance=4
        )

        # Verify final risk score
        self.assertEqual(result["risk_score"], 51.0)

        # Verify risk classification
        self.assertEqual(result["risk_level"], "MEDIUM")

        # Verify all five factors are present
        self.assertEqual(len(result["factor_scores"]), 5)

        # Verify weighted contributions
        self.assertAlmostEqual(
            sum(result["weighted_contributions"].values()),
            result["risk_score"]
        )

        # Verify explanations
        self.assertEqual(len(result["explanations"]), 5)


    def test_zero_changes(self):

        # No functions are changed or affected
        result = self.engine.calculate_risk(
            total_functions=10,
            affected_count=0,
            direct_count=0,
            added=0,
            modified=0,
            deleted=0,
            max_distance=0
        )

        # No detected changes means zero risk score
        self.assertEqual(result["risk_score"], 0.0)

        self.assertEqual(result["risk_level"], "LOW")



    def test_invalid_combined_counts(self):

        # Changed + affected cannot exceed total
        with self.assertRaises(ValueError):

            self.engine.calculate_risk(
                total_functions=10,
                affected_count=8,
                direct_count=4,
                added=2,
                modified=3,
                deleted=1,
                max_distance=2
            )