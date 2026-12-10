"""Seventh numbered revision of the baseball game."""

import json
import random
import time
from datetime import datetime
from pathlib import Path


CHARACTERS = "0123456789abcdefghijklmnopqrstuvwxyz"
MAX_ATTEMPTS = 20
VERSION = 7
RECORDS_FILE = Path(__file__).with_name("baseball_records.json")


def create_answer():
    """Return three different characters for one game."""
    return random.sample(CHARACTERS, 3)


def check_guess(answer, guess):
    """Return the number of strikes and balls in a guess."""
    strikes = sum(answer[index] == guess[index] for index in range(3))
    balls = sum(character in answer for character in guess) - strikes
    return strikes, balls


def format_hit_panel(hit_history, blink_visible=True):
    """Format the three most recent hit guesses as fixed-width slots."""
    slots = hit_history[-3:]
    slots.extend(["---"] * (3 - len(slots)))

    formatted_slots = []
    for hit_guess in slots:
        if not blink_visible and hit_guess != "---":
            hit_guess = " " * len(hit_guess)
        formatted_slots.append(f"[{hit_guess}]")
    return "".join(formatted_slots)


def show_result(strikes, balls, hit_history, has_new_hit=False):
    """Show the score and slowly blink all displayed hit characters."""
    result = f"{strikes} Strike, {balls} Ball"

    if not has_new_hit:
        print(f"{result}  {format_hit_panel(hit_history)}")
        return

    blink_states = (True, False, True, False, True)
    for frame, blink_visible in enumerate(blink_states):
        panel = format_hit_panel(hit_history, blink_visible)
        print(f"\r{result}  {panel}", end="", flush=True)
        if frame < len(blink_states) - 1:
            time.sleep(0.5)
    print()


def create_game_record(user_id, attempts, won, started_at, start_counter):
    ended_at = datetime.now().astimezone()
    return {
        "user_id": user_id,
        "attempts": attempts,
        "won": won,
        "started_at": started_at.isoformat(timespec="milliseconds"),
        "ended_at": ended_at.isoformat(timespec="milliseconds"),
        "elapsed_seconds": round(time.perf_counter() - start_counter, 3),
        "played_at": ended_at.isoformat(timespec="seconds"),
    }


def format_elapsed_time(record):
    elapsed = record.get("elapsed_seconds")
    ended_at = record.get("ended_at") or record.get("played_at")
    try:
        end_time = datetime.fromisoformat(ended_at).strftime("%y%m%d:%H:%M")
    except (TypeError, ValueError):
        end_time = "date unknown"

    if not isinstance(elapsed, (int, float)) or elapsed < 0:
        return f"time unknown ({end_time})"
    return f"{elapsed:.2f}s ({end_time})"


def ranking_sort_key(record):
    elapsed = record.get("elapsed_seconds")
    attempts = record.get("attempts", MAX_ATTEMPTS + 1)
    played_at = record.get("played_at", "")

    if isinstance(elapsed, (int, float)) and elapsed >= 0:
        return 0, elapsed, attempts, played_at
    return 1, float("inf"), attempts, played_at


def play_game(user_id):
    answer = create_answer()
    started_at = datetime.now().astimezone()
    start_counter = time.perf_counter()
    hit_history = []
    print("\nGuess the three different characters (0-9, a-z).")
    print("The right panel keeps up to three hit guesses; hit characters blink.")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        guess = input(f"Attempt {attempt}/{MAX_ATTEMPTS}: ").strip().lower()

        if (
            len(guess) != 3
            or len(set(guess)) != 3
            or any(character not in CHARACTERS for character in guess)
        ):
            print("Enter exactly three different characters from 0-9 and a-z.")
            continue

        strikes, balls = check_guess(answer, guess)
        has_new_hit = any(character in answer for character in guess)
        if has_new_hit:
            hit_history.append(guess)
            if len(hit_history) > 3:
                hit_history.pop(0)
        show_result(strikes, balls, hit_history, has_new_hit)

        if strikes == 3:
            print(f"Congratulations, {user_id}! You solved it in {attempt} attempts.")
            return create_game_record(user_id, attempt, True, started_at, start_counter)

    print(f"Game over. The answer was {''.join(answer)}.")
    return create_game_record(user_id, MAX_ATTEMPTS, False, started_at, start_counter)


def load_records():
    if not RECORDS_FILE.exists():
        return []

    records = json.loads(RECORDS_FILE.read_text(encoding="utf-8"))
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise ValueError("The records file must contain a JSON list of game records.")
    return records


def save_records(records):
    RECORDS_FILE.write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def show_ranking(records):
    best_records = {}
    for record in records:
        if not record.get("won"):
            continue

        user_id = record.get("user_id")
        if not isinstance(user_id, str):
            continue

        current_best = best_records.get(user_id)
        if current_best is None or ranking_sort_key(record) < ranking_sort_key(current_best):
            best_records[user_id] = record

    ranking = sorted(best_records.values(), key=ranking_sort_key)
    print("\n=== Best Records ===")
    if not ranking:
        print("No winning records yet.")
    else:
        for rank, record in enumerate(ranking[:10], start=1):
            print(
                f"{rank}. {record['user_id']} - "
                f"{format_elapsed_time(record)} - {record['attempts']} attempts"
            )

    print("\n=== All Game Records (ranking order) ===")
    if not records:
        print("No game records yet.")
        return

    history = sorted(records, key=ranking_sort_key)
    for record_number, record in enumerate(history, start=1):
        result = "WIN" if record.get("won") else "LOSS"
        print(
            f"{record_number}. {record.get('user_id', 'unknown user')} - "
            f"{format_elapsed_time(record)} - "
            f"{record.get('attempts', 'unknown')} attempts - {result}"
        )


def main():
    print(f"{Path(__file__).name} - Version {VERSION}")

    try:
        records = load_records()
    except (OSError, ValueError) as error:
        print(f"Could not load game records: {error}")
        return

    while True:
        print("\n=== Number Baseball ===")
        print("1. Play")
        print("2. Show ranking")
        print("0. Exit")
        choice = input("Select: ").strip()

        if choice == "1":
            user_id = input("User ID: ").strip()
            if not user_id:
                print("User ID cannot be empty.")
                continue

            game_record = play_game(user_id)
            records.append(game_record)
            try:
                save_records(records)
            except OSError as error:
                print(f"Could not save this game record: {error}")
            print(f"\nGame elapsed time: {format_elapsed_time(game_record)}")
            show_ranking(records)
        elif choice == "2":
            show_ranking(records)
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Choose 1, 2, or 0.")


if __name__ == "__main__":
    main()
