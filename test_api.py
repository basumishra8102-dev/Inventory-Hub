
import sys
import unittest
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app import app
from database import get_db_connection


class InventoryHubAPITest(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def setUp(self):
        with get_db_connection() as conn:
            conn.execute("DELETE FROM products")

    def test_health_api(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["success"])

    def test_add_product(self):
        response = self.client.post("/api/products", json={
            "name": "Test Laptop",
            "category": "Electronics",
            "price": 50000,
            "quantity": 10
        })

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json["success"])

    def test_get_products(self):
        self.client.post("/api/products", json={
            "name": "Test Mouse",
            "category": "Electronics",
            "price": 500,
            "quantity": 20
        })

        response = self.client.get("/api/products")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["count"], 1)

    def test_update_product(self):
        created = self.client.post("/api/products", json={
            "name": "Old Product",
            "category": "General",
            "price": 100,
            "quantity": 5
        })

        product_id = created.json["data"]["id"]

        response = self.client.put(
            f"/api/products/{product_id}",
            json={
                "name": "Updated Product",
                "category": "General",
                "price": 200,
                "quantity": 15
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["data"]["name"], "Updated Product")

    def test_delete_product(self):
        created = self.client.post("/api/products", json={
            "name": "Delete Product",
            "category": "General",
            "price": 100,
            "quantity": 5
        })

        product_id = created.json["data"]["id"]

        response = self.client.delete(
            f"/api/products/{product_id}"
        )

        self.assertEqual(response.status_code, 200)

    def test_invalid_product(self):
        response = self.client.post("/api/products", json={
            "name": "",
            "category": "General",
            "price": 100,
            "quantity": 5
        })

        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
