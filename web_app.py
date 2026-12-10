"""Flask web interface for the Number Baseball game.

Run ``.\\.venv\\Scripts\\python.exe .\\web_app.py`` from the project directory and
open http://127.0.0.1:5000.
Set FLASK_SECRET_KEY to a persistent random value when hosting beyond local use.
"""

import os
import secrets
import threading
import time
import uuid
from datetime import date, datetime

from flask import Flask, jsonify, render_template, request, session

import baseball


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

active_games = {}
games_lock = threading.Lock()


def _record_summary(record):
    return {
        "user_id": record.get("user_id", "unknown user"),
        "time": baseball.format_elapsed_time(record),
        "attempts": record.get("attempts", "unknown"),
        "result": "WIN" if record.get("won") else "LOSS",
    }


def _record_played_date(record):
    for timestamp in (record.get("ended_at"), record.get("played_at")):
        if not isinstance(timestamp, str):
            continue
        try:
            played_at = datetime.fromisoformat(timestamp)
        except ValueError:
            continue
        if played_at.tzinfo is not None:
            played_at = played_at.astimezone()
        return played_at.date()
    return None


def _rankings(records, today=None):
    if today is None:
        today = datetime.now().astimezone().date()

    best_records = {}
    for record in records:
        if not record.get("won") or _record_played_date(record) != today:
            continue

        user_id = record.get("user_id")
        if not isinstance(user_id, str):
            continue

        current_best = best_records.get(user_id)
        if (
            current_best is None
            or baseball.ranking_sort_key(record)
            < baseball.ranking_sort_key(current_best)
        ):
            best_records[user_id] = record

    ranking = sorted(best_records.values(), key=baseball.ranking_sort_key)
    history = sorted(records, key=baseball.ranking_sort_key)
    return {
        "ranking_date": today.isoformat(),
        "ranking": [
            {"rank": rank, **_record_summary(record)}
            for rank, record in enumerate(ranking[:10], start=1)
        ],
        "history": [_record_summary(record) for record in history],
    }


@app.get("/")
def index():
    return render_template(
        "index.html",
        version=baseball.VERSION,
        max_attempts=baseball.MAX_ATTEMPTS,
    )


@app.get("/api/state")
def game_state():
    game_id = session.get("game_id")
    if not game_id:
        return jsonify({"active": False})

    with games_lock:
        game = active_games.get(game_id)
        if game is None:
            session.pop("game_id", None)
            session.pop("user_id", None)
            return jsonify({"active": False})

        return jsonify(
            {
                "active": True,
                "user_id": game["user_id"],
                "attempts": game["attempts"],
                "hit_history": game["hit_history"][-3:],
            }
        )


@app.post("/api/reset")
def reset_game():
    game_id = session.pop("game_id", None)
    session.pop("user_id", None)
    if game_id:
        with games_lock:
            active_games.pop(game_id, None)
    return jsonify({"reset": True})


@app.post("/api/start")
def start_game():
    payload = request.get_json()
    user_id = payload.get("user_id") if isinstance(payload, dict) else None
    if not isinstance(user_id, str) or not user_id.strip() or len(user_id.strip()) > 40:
        return jsonify({"error": "사용자 ID를 입력해 주세요."}), 400
    user_id = user_id.strip()

    previous_game_id = session.get("game_id")
    game_id = uuid.uuid4().hex
    with games_lock:
        if previous_game_id:
            active_games.pop(previous_game_id, None)
        active_games[game_id] = {
            "user_id": user_id,
            "answer": baseball.create_answer(),
            "attempts": 0,
            "hit_history": [],
            "started_at": datetime.now().astimezone(),
            "start_counter": time.perf_counter(),
        }

    session["game_id"] = game_id
    session["user_id"] = user_id
    return jsonify({"user_id": user_id, "max_attempts": baseball.MAX_ATTEMPTS})


@app.post("/api/guess")
def submit_guess():
    payload = request.get_json()
    guess = payload.get("guess") if isinstance(payload, dict) else None
    if not isinstance(guess, str):
        guess = ""
    guess = guess.strip().lower()
    if (
        len(guess) != 3
        or len(set(guess)) != 3
        or any(character not in baseball.CHARACTERS for character in guess)
    ):
        return jsonify(
            {"error": "0-9와 a-z 중 서로 다른 문자 세 개를 입력해 주세요."}
        ), 400

    game_id = session.get("game_id")
    if not game_id:
        return jsonify({"error": "먼저 새 게임을 시작해 주세요."}), 409

    with games_lock:
        game = active_games.get(game_id)
        if game is None:
            session.pop("game_id", None)
            session.pop("user_id", None)
            return jsonify({"error": "게임을 찾을 수 없습니다. 새 게임을 시작해 주세요."}), 409

        game["attempts"] += 1
        strikes, balls = baseball.check_guess(game["answer"], guess)
        has_hit = any(character in game["answer"] for character in guess)
        if has_hit:
            game["hit_history"].append(guess)

        won = strikes == 3
        finished = won or game["attempts"] >= baseball.MAX_ATTEMPTS
        response = {
            "attempt": game["attempts"],
            "strikes": strikes,
            "balls": balls,
            "has_hit": has_hit,
            "hit_history": game["hit_history"][-3:],
            "finished": finished,
            "won": won,
        }

        if finished:
            record = baseball.create_game_record(
                game["user_id"],
                game["attempts"],
                won,
                game["started_at"],
                game["start_counter"],
            )
            try:
                records = baseball.load_records()
                records.append(record)
                baseball.save_records(records)
            except (OSError, ValueError) as error:
                app.logger.exception("Could not save the completed game record")
                if not won:
                    response["answer"] = "".join(game["answer"])
                response["record"] = _record_summary(record)
                response["error"] = f"게임은 끝났지만 기록을 저장하지 못했습니다: {error}"
                active_games.pop(game_id, None)
                session.pop("game_id", None)
                session.pop("user_id", None)
                return jsonify(
                    response
                ), 500

            if not won:
                response["answer"] = "".join(game["answer"])
            response["record"] = _record_summary(record)
            active_games.pop(game_id, None)
            session.pop("game_id", None)
            session.pop("user_id", None)

    return jsonify(response)


@app.get("/api/records")
def records():
    try:
        return jsonify(_rankings(baseball.load_records()))
    except (OSError, ValueError) as error:
        app.logger.exception("Could not load game records")
        return jsonify({"error": f"기록을 불러오지 못했습니다: {error}"}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
