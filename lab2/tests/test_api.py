from __future__ import annotations

import copy
import unittest

import app as app_module

ORIGINAL = copy.deepcopy(app_module.LOTTERIES)


class LotteryApiTests(unittest.TestCase):
    def setUp(self):
        app_module.LOTTERIES[:] = copy.deepcopy(ORIGINAL)
        app_module.NEXT_ID = 5
        app_module.app.config.update(TESTING=True)
        self.client = app_module.app.test_client()

    def test_list_lotteries(self):
        response = self.client.get("/api/lotteries")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()), 4)

    def test_sort_by_ticket_price(self):
        response = self.client.get("/api/lotteries?sort=ticket_price&order=desc")
        prices = [item["ticket_price"] for item in response.get_json()]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_invalid_sort_field(self):
        response = self.client.get("/api/lotteries?sort=unknown")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Неверное поле", response.get_json()["error"])

    def test_stats(self):
        response = self.client.get("/api/lotteries/stats")
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["count"], 4)
        self.assertEqual(data["numeric"]["ticket_price"]["min"], 100.0)
        self.assertEqual(data["numeric"]["ticket_price"]["max"], 250.0)
        self.assertEqual(data["numeric"]["ticket_price"]["average"], 175.0)

    def test_create_lottery(self):
        payload = {
            "title": "Тестовая лотерея",
            "draw_date": "2026-07-01",
            "ticket_price": 300,
            "prize_fund": 1000000,
            "winners_count": 3,
            "status": "запланирована",
        }
        response = self.client.post("/api/lotteries", json=payload)
        self.assertEqual(response.status_code, 201)
        created = response.get_json()
        self.assertEqual(created["id"], 5)
        self.assertEqual(created["title"], "Тестовая лотерея")

    def test_create_rejects_invalid_payload(self):
        response = self.client.post(
            "/api/lotteries",
            json={"title": "", "draw_date": "2026-07-01", "ticket_price": -1,
                  "prize_fund": 0, "winners_count": 0, "status": "запланирована"},
        )
        self.assertEqual(response.status_code, 400)

    def test_update_lottery(self):
        response = self.client.put("/api/lotteries/1", json={"status": "отменена", "winners_count": 0})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "отменена")
        self.assertEqual(response.get_json()["winners_count"], 0)

    def test_get_missing_lottery(self):
        response = self.client.get("/api/lotteries/999")
        self.assertEqual(response.status_code, 404)

    def test_delete_lottery(self):
        response = self.client.delete("/api/lotteries/1")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(len(self.client.get("/api/lotteries").get_json()), 3)

    def test_delete_missing_lottery(self):
        response = self.client.delete("/api/lotteries/999")
        self.assertEqual(response.status_code, 404)

    def test_swagger_docs(self):
        response = self.client.get("/apidocs/")
        self.assertEqual(response.status_code, 200)
        spec = self.client.get("/apispec_1.json")
        self.assertEqual(spec.status_code, 200)
        self.assertIn("/api/lotteries", spec.get_json()["paths"])


if __name__ == "__main__":
    unittest.main()
