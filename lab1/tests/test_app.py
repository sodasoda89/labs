from __future__ import annotations

import unittest
from pathlib import Path

from app import app

BASE = Path(__file__).resolve().parents[1]
SAMPLE = BASE / "static" / "sample.png"


class AppTests(unittest.TestCase):
    def setUp(self):
        app.config.update(TESTING=True)
        self.client = app.test_client()

    def test_index_has_captcha(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Проверка, что вы не робот", response.get_data(as_text=True))

    def test_upload_with_correct_captcha(self):
        self.client.get("/")
        with self.client.session_transaction() as session:
            answer = session["captcha_answer"]
        response = self.client.post(
            "/",
            data={
                "image": (SAMPLE.open("rb"), "sample.png"),
                "shift": "35",
                "captcha": answer,
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 200)
        text = response.get_data(as_text=True)
        self.assertIn("Результат обработки", text)
        self.assertIn("Распределение цветов", text)

    def test_wrong_captcha_rejected(self):
        self.client.get("/")
        response = self.client.post(
            "/",
            data={
                "image": (SAMPLE.open("rb"), "sample.png"),
                "shift": "35",
                "captcha": "0",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Неверный ответ", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
