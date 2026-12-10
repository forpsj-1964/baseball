import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

import baseball
import web_app


class WebGameTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.records_path = Path(self.temp_dir.name) / "records.json"
        self.records_patch = patch.object(baseball, "RECORDS_FILE", self.records_path)
        self.records_patch.start()
        self.answer_patch = patch.object(baseball, "create_answer", return_value=["1", "2", "3"])
        self.answer_patch.start()
        web_app.active_games.clear()
        web_app.app.config["TESTING"] = True
        self.client = web_app.app.test_client()

    def tearDown(self):
        self.answer_patch.stop()
        self.records_patch.stop()
        web_app.active_games.clear()
        self.temp_dir.cleanup()

    def start_game(self):
        return self.client.post("/api/start", json={"user_id": "tester"})

    def test_start_page_has_compact_id_dialog_and_today_ranking(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"WEB GAME", response.data)
        self.assertIn(b"V7", response.data)
        self.assertIn(b'id="start-dialog"', response.data)
        self.assertIn(b'id="open-start-dialog"', response.data)
        self.assertIn("오늘 순위".encode("utf-8"), response.data)
        self.assertIn(b'id="open-ranking-dialog"', response.data)
        self.assertIn(b'id="open-history-dialog"', response.data)
        self.assertIn(b'id="ranking-dialog"', response.data)
        self.assertIn(b'id="history-dialog"', response.data)

    def test_background_art_is_removed(self):
        response = self.client.get("/")

        self.assertNotIn(b"backdrop-layer", response.data)
        self.assertNotIn(b"baseball-art", response.data)
        self.assertEqual(self.client.get("/static/baseball-art/batter.svg").status_code, 404)
        self.assertEqual(self.client.get("/static/stadium.svg").status_code, 404)

    def test_invalid_guess_does_not_consume_attempt(self):
        self.start_game()

        response = self.client.post("/api/guess", json={"guess": "11a"})

        self.assertEqual(response.status_code, 400)
        state = self.client.get("/api/state").get_json()
        self.assertEqual(state["attempts"], 0)

    def test_refresh_reset_discards_active_game_without_recording_it(self):
        self.start_game()
        self.client.post("/api/guess", json={"guess": "1ab"})

        response = self.client.post("/api/reset", json={})

        self.assertEqual(response.get_json(), {"reset": True})
        self.assertFalse(self.client.get("/api/state").get_json()["active"])
        self.assertFalse(self.records_path.exists())

    def test_hit_guess_and_win_are_recorded_and_ranked(self):
        self.start_game()
        hit_response = self.client.post("/api/guess", json={"guess": "1ab"})
        hit = hit_response.get_json()

        self.assertEqual(hit["hit_history"], ["1ab"])
        self.assertEqual((hit["strikes"], hit["balls"]), (1, 0))

        win_response = self.client.post("/api/guess", json={"guess": "123"})
        win = win_response.get_json()

        self.assertTrue(win["finished"])
        self.assertTrue(win["won"])
        self.assertEqual(win["record"]["attempts"], 2)
        self.assertEqual(len(json.loads(self.records_path.read_text(encoding="utf-8"))), 1)

        rankings = self.client.get("/api/records").get_json()
        self.assertEqual(rankings["ranking"][0]["user_id"], "tester")
        self.assertEqual(rankings["history"][0]["result"], "WIN")

    def test_twenty_misses_save_a_loss_record(self):
        self.start_game()

        for attempt in range(baseball.MAX_ATTEMPTS):
            response = self.client.post("/api/guess", json={"guess": "abc"})

        result = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertTrue(result["finished"])
        self.assertFalse(result["won"])
        self.assertEqual(result["answer"], "123")

        rankings = self.client.get("/api/records").get_json()
        self.assertEqual(rankings["ranking"], [])
        self.assertEqual(rankings["history"][0]["result"], "LOSS")

    def test_record_write_failure_is_reported_after_game_ends(self):
        self.start_game()
        with patch.object(baseball, "save_records", side_effect=OSError("disk full")):
            response = self.client.post("/api/guess", json={"guess": "123"})

        self.assertEqual(response.status_code, 500)
        self.assertTrue(response.get_json()["finished"])
        self.assertIn("disk full", response.get_json()["error"])
        self.assertFalse(self.client.get("/api/state").get_json()["active"])

    def test_ranking_only_uses_today_but_history_keeps_older_games(self):
        records = [
            {
                "user_id": "today-player",
                "won": True,
                "attempts": 5,
                "elapsed_seconds": 9,
                "ended_at": "2026-12-09T08:00:00+09:00",
            },
            {
                "user_id": "today-player",
                "won": True,
                "attempts": 4,
                "elapsed_seconds": 6,
                "ended_at": "2026-12-09T09:00:00+09:00",
            },
            {
                "user_id": "yesterday-player",
                "won": True,
                "attempts": 1,
                "elapsed_seconds": 1,
                "played_at": "2026-12-08T23:59:00+09:00",
            },
        ]

        result = web_app._rankings(records, today=date(2026, 12, 9))

        self.assertEqual(result["ranking_date"], "2026-12-09")
        self.assertEqual([row["user_id"] for row in result["ranking"]], ["today-player"])
        self.assertEqual(result["ranking"][0]["attempts"], 4)
        self.assertEqual(len(result["history"]), 3)


if __name__ == "__main__":
    unittest.main()
