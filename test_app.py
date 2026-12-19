import os
import tempfile
import unittest

import app as shortener


class UrlShortenerTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_db_path = shortener.DB_PATH
        shortener.DB_PATH = os.path.join(self.tmp.name, "urls.db")
        shortener.init_db()
        shortener.app.config.update(TESTING=True)
        self.client = shortener.app.test_client()

    def tearDown(self):
        shortener.DB_PATH = self.original_db_path
        self.tmp.cleanup()

    def shorten(self, url="https://example.com/very/long/path"):
        return self.client.post("/shorten", json={"url": url})

    def test_shorten_returns_code_and_short_url(self):
        response = self.shorten()
        self.assertEqual(response.status_code, 201)
        payload = response.get_json()
        self.assertEqual(len(payload["code"]), 6)
        self.assertTrue(payload["short_url"].endswith("/" + payload["code"]))

    def test_shortening_same_url_reuses_code(self):
        first = self.shorten().get_json()
        second = self.shorten().get_json()
        self.assertEqual(first["code"], second["code"])
        self.assertEqual(len(self.client.get("/stats").get_json()), 1)

    def test_distinct_urls_get_distinct_codes(self):
        first = self.shorten("https://example.com/a").get_json()
        second = self.shorten("https://example.com/b").get_json()
        self.assertNotEqual(first["code"], second["code"])

    def test_invalid_urls_are_rejected(self):
        for payload in ({}, {"url": ""}, {"url": "example.com"}, {"url": "ftp://example.com"}):
            with self.subTest(payload=payload):
                response = self.client.post("/shorten", json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn("Invalid URL", response.get_json()["error"])

    def test_redirect_counts_clicks(self):
        code = self.shorten().get_json()["code"]
        first = self.client.get("/" + code)
        second = self.client.get("/" + code)
        self.assertEqual(first.status_code, 302)
        self.assertEqual(first.headers["Location"], "https://example.com/very/long/path")
        self.assertEqual(second.status_code, 302)

        stats = self.client.get("/stats").get_json()
        self.assertEqual(stats[0]["clicks"], 2)

    def test_unknown_code_returns_404(self):
        self.assertEqual(self.client.get("/missing").status_code, 404)

    def test_stats_sorted_by_clicks(self):
        popular = self.shorten("https://example.com/popular").get_json()["code"]
        quiet = self.shorten("https://example.com/quiet").get_json()["code"]
        self.client.get("/" + popular)
        self.client.get("/" + popular)
        self.client.get("/" + quiet)

        stats = self.client.get("/stats").get_json()
        self.assertEqual([row["code"] for row in stats], [popular, quiet])
        self.assertEqual(stats[0]["clicks"], 2)
        self.assertEqual(stats[1]["clicks"], 1)

    def test_generate_code_uses_six_alphanumeric_chars(self):
        code = shortener.generate_code()
        self.assertEqual(len(code), 6)
        self.assertTrue(code.isalnum())

    def test_init_db_is_idempotent(self):
        shortener.init_db()
        self.assertEqual(self.client.get("/stats").status_code, 200)


if __name__ == "__main__":
    unittest.main()
