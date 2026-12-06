from __future__ import annotations

import unittest

from main import application
from werkzeug.test import Client


class CombinedAppTests(unittest.TestCase):
    def setUp(self):
        self.client = Client(application)

    def test_lab1_root(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Сдвиг изображения", response.get_data(as_text=True))

    def test_lab1_demo(self):
        response = self.client.get("/demo")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Результат обработки", response.get_data(as_text=True))

    def test_lab2_api(self):
        response = self.client.get("/lab2/api/lotteries")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.get_json()), 4)

    def test_lab2_stats(self):
        response = self.client.get("/lab2/api/lotteries/stats")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["count"], 4)

    def test_lab2_swagger(self):
        response = self.client.get("/lab2/apidocs/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("/lab2/flasgger_static", response.get_data(as_text=True))

    def test_lab2_static_asset(self):
        response = self.client.get("/lab2/flasgger_static/swagger-ui.css")
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
