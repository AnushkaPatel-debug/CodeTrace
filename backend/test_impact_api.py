import unittest
from fastapi.testclient import TestClient
from app.main import app

# Create a client to simulate HTTP requests
client = TestClient(app)


class TestImpactAPI(unittest.TestCase):

    # Sample Python code for testing
    source = """
def payment():
    pass

def checkout():
    payment()

def place_order():
    checkout()
"""

    def test_single_impact_success(self):

        # Send a POST request to the impact endpoint
        response = client.post("/api/v1/impact", json={
            "source_code": self.source,
            "changed_function": "payment"
        })

        # Verify successful HTTP response
        self.assertEqual(response.status_code, 200)

        # Convert JSON response into a dictionary
        data = response.json()

        # Verify the analysis results
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["summary"]["total_affected"], 2)
        self.assertEqual(
            data["summary"]["impact_percentage"], 66.67
        )
    def test_invalid_syntax(self):

        # Send Python code with a missing colon
        response = client.post("/api/v1/impact", json={
            "source_code": "def payment()",
            "changed_function": "payment"
        })

        # Verify that invalid syntax returns HTTP 400
        self.assertEqual(response.status_code, 400)

        # Verify the error line number
        self.assertEqual(response.json()["detail"]["line"], 1)
    def test_unknown_function(self):

        # Request analysis of a nonexistent function
        response = client.post("/api/v1/impact", json={
            "source_code": self.source,
            "changed_function": "unknown"
        })

        # Verify that an unknown function returns HTTP 404
        self.assertEqual(response.status_code, 404)

        # Verify the error message
        self.assertEqual(
            response.json()["detail"],
            "Function not found in dependency graph"
        )

    def test_empty_source_code(self):
 
        # Send an empty source code field
        response = client.post("/api/v1/impact", json={
            "source_code": "",
            "changed_function": "payment"
        })

        # Verify that Pydantic rejects invalid input
        self.assertEqual(response.status_code, 422)
    def test_multiple_impact_success(self):

        # Analyze two modified functions together
        response = client.post("/api/v1/impact/multiple", json={
            "source_code": self.source,
            "changed_functions": ["payment", "checkout"]
        })

        # Verify successful response
        self.assertEqual(response.status_code, 200)

        data = response.json()

        # Verify the impact summary
        self.assertEqual(data["summary"]["total_changed"], 2)
        self.assertEqual(data["summary"]["total_affected"], 1)
        self.assertEqual(data["summary"]["impact_percentage"], 33.33)

    def test_duplicate_functions(self):

        # Supply the same function twice
        response = client.post("/api/v1/impact/multiple", json={
            "source_code": self.source,
            "changed_functions": ["payment", "payment"]
        })

        # Verify successful response
        self.assertEqual(response.status_code, 200)

        data = response.json()

        # Verify that duplicate names are removed
        self.assertEqual(data["changed_functions"], ["payment"])
        self.assertEqual(data["summary"]["total_changed"], 1)
        self.assertEqual(data["summary"]["total_affected"], 2)

    def test_empty_changed_functions(self):

        # Send an empty list of modified functions
        response = client.post("/api/v1/impact/multiple", json={
            "source_code": self.source,
            "changed_functions": []
        })

        # Verify that Pydantic rejects the request
        self.assertEqual(response.status_code, 422)

    def test_multiple_unknown_function(self):

        # Include a function that does not exist
        response = client.post("/api/v1/impact/multiple", json={
            "source_code": self.source,
            "changed_functions": ["payment", "unknown"]
        })

        # Verify that the unknown function is rejected
        self.assertEqual(response.status_code, 404)