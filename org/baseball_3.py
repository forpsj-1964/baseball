"""Third numbered revision of the baseball game."""

import json
import random
import time
from datetime import datetime
from pathlib import Path


CHARACTERS = "0123456789abcdefghijklmnopqrstuvwxyz"
MAX_ATTEMPTS = 20
VERSION = 3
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
    for hit_pattern in slots:
        if not blink_visible:
            hit_pattern = "".join(" " if character != "-" else "-" for character in hit_pattern)
        formatted_slots.append(f"[{hit_pattern}]")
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


def play_game(user_id):
    answer = create_answer()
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
        hit_pattern = "".join(
            character if character in answer else "-" for character in guess
        )
        has_new_hit = hit_pattern != "---"
        if has_new_hit:
            hit_history.append(hit_pattern)
            if len(hit_history) > 3:
                hit_history.pop(0)
        show_result(strikes, balls, hit_history, has_new_hit)

        if strikes == 3:
            print(f"Congratulations, {user_id}! You solved it in {attempt} attempts.")
            return {
                "user_id": user_id,
                "attempts": attempt,
                "won": True,
                "played_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            }

    print(f"Game over. The answer was {''.join(answer)}.")
    return {
        "user_id": user_id,
        "attempts": MAX_ATTEMPTS,
        "won": False,
        "played_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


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
        if current_best is None or record.get("attempts", MAX_ATTEMPTS + 1) < current_best.get(
            "attempts", MAX_ATTEMPTS + 1
        ):
            best_records[user_id] = record

    ranking = sorted(
        best_records.values(),
        key=lambda record: (record.get("attempts", MAX_ATTEMPTS + 1), record.get("played_at", "")),
    )
    print("\n=== Best Records ===")
    if not ranking:
        print("No winning records yet.")
        return

    for rank, record in enumerate(ranking[:10], start=1):
        print(
            f"{rank}. {record['user_id']} - "
            f"{record['attempts']} attempts ({record.get('played_at', 'unknown date')})"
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

            records.append(play_game(user_id))
            try:
                save_records(records)
            except OSError as error:
                print(f"Could not save this game record: {error}")
        elif choice == "2":
            show_ranking(records)
        elif choice == "0":
            print("Goodbye.")
            break
        else:
            print("Choose 1, 2, or 0.")


if __name__ == "__main__":
    main()
