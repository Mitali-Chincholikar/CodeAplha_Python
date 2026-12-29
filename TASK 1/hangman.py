"""
TASK 1 - Hangman Game (Advanced)

A complete, fully-featured text-based Hangman game. Pure Python, no
dependencies, no files or APIs required to play.

Advanced features beyond the basic requirements:
- 4 difficulty levels (wrong-guess allowance + word pool size)
- 4 word categories + "any category" option
- Hint system: reveals a letter, but costs 1 wrong guess (risk/reward)
- ASCII hangman drawing that builds up stage by stage
- Running stats: games, wins, losses, win streak, best streak, hints used
- Stats are saved to a JSON file and restored on next launch
- Letter-frequency report of your most-missed letters at game end
- Input validation, mid-game quit, clean EOF/Ctrl+C handling

Key concepts: random, while loop, if-elif, strings, lists, dictionaries,
json file handling.
Run:  python3 hangman.py
"""

import collections
import json
import os
import random
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STATS_FILE = os.path.join(SCRIPT_DIR, "hangman_stats.json")

# Word bank organised by category
WORD_BANK = {
    "Python & Programming": [
        "python", "variable", "function", "dictionary", "algorithm",
        "debugging", "interpreter", "string", "loop", "library",
    ],
    "Tech & Computers": [
        "keyboard", "monitor", "developer", "hardware", "software",
        "network", "server", "browser", "database", "keyboard",
    ],
    "Animals": [
        "elephant", "giraffe", "monkey", "penguin", "rabbit",
        "dolphin", "tiger", "kangaroo", "butterfly", "dragonfly",
    ],
    "General Knowledge": [
        "geography", "history", "planet", "continent", "volcano",
        "eclipse", "universe", "language", "science", "challenge",
    ],
}

# Difficulty: (max wrong guesses, max word length considered)
DIFFICULTY = {
    "1 - Easy": {"wrong": 8, "max_len": 8},
    "2 - Medium": {"wrong": 6, "max_len": 10},
    "3 - Hard": {"wrong": 4, "max_len": 12},
    "4 - Expert": {"wrong": 3, "max_len": 14},
}

MAX_HINTS_PER_GAME = 3

# ASCII art for each stage: index 0 = start ... last = game over
HANGMAN_STAGES = [
    """
      +---+
      |   |
      |
      |
      |
      |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |
      |
      |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |   |
      |
      |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |   |
      |   /
      |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |   |
      |   / \\
      |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |   |
      |   / \\
      |   |
      |
     =====""",
    """
      +---+
      |   |
      |   O
      |   |
      |   / \\
      |   |
      |   /
     =====""",
]


def clear_screen():
    """Clear the console between rounds for a clean look."""
    if sys.stdin.isatty() and sys.stdout.isatty():
        try:
            os.system("cls" if os.name == "nt" else "clear")
        except OSError:
            pass


def ask(prompt):
    """
    Read one line of input.

    Returns the stripped string, or None when input is closed
    (Ctrl+D / Ctrl+C / end of piped input).
    """
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        return None


def load_stats():
    """Load saved stats from JSON, or return a fresh dict if none/invalid."""
    default = {
        "games": 0, "wins": 0, "losses": 0,
        "streak": 0, "best_streak": 0, "hints_used": 0,
    }
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for key in default:
                if key in data and isinstance(data[key], int):
                    default[key] = data[key]
        return default
    except (OSError, ValueError):
        return default


def save_stats(stats):
    """Persist stats to JSON so progress survives between games."""
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)
    except OSError:
        pass  # stats are a nice-to-have; never crash the game over them


def pick_word(category, max_len):
    """Pick a random word from the chosen category within the length limit."""
    if category == "any":
        pool = [w for words in WORD_BANK.values() for w in words]
    else:
        pool = WORD_BANK.get(category, [])
    pool = [w for w in pool if len(w) <= max_len] or pool
    return random.choice(pool)


def display_word(word, guessed):
    """Return the word with unguessed letters hidden as underscores."""
    return " ".join(ch if ch in guessed else "_" for ch in word)


def hangman_art(wrong):
    """Return the ASCII stage for the given number of wrong guesses."""
    return HANGMAN_STAGES[min(wrong, len(HANGMAN_STAGES) - 1)]


def get_guess(guessed):
    """
    Read and validate one move.

    Returns one of: ('letter', letter), ('hint', None), ('quit', None),
    or ('eof', None) when input is closed.
    """
    while True:
        raw = ask("\nGuess a letter  (or '?' for a hint, 'q' to quit): ")
        if raw is None:
            return ("eof", None)
        low = raw.lower()

        if low in ("q", "quit", "exit"):
            return ("quit", None)
        if low in ("?", "hint"):
            return ("hint", None)
        if not low:
            print("Please enter a letter, '?' for a hint, or 'q' to quit.")
        elif len(low) != 1 or not low.isalpha():
            print("Please enter ONE letter only (a-z), or 'h'/'q'.")
        elif low in guessed:
            print(f"You already guessed '{low}'. Try a different letter.")
        else:
            return ("letter", low)


def play_round(difficulty, category):
    """
    Play one full game.

    Returns "win", "lose", or "quit".
    """
    settings = DIFFICULTY[difficulty]
    word = pick_word(category, settings["max_len"])
    guessed = set()
    wrong = 0
    hints_left = MAX_HINTS_PER_GAME
    wrong_letters = collections.Counter()

    print("\n" + "=" * 52)
    print("             THE HANGMAN GAME")
    print("=" * 52)
    print(f"Difficulty : {difficulty}")
    print(f"Category   : {category}")
    print(f"Word length: {len(word)} letters")
    print(f"Wrong guesses allowed: {settings['wrong']}")
    print(f"Hints available: {hints_left} (each hint costs 1 wrong guess)")

    while wrong < settings["wrong"]:
        print("\n" + hangman_art(wrong))
        print(f"\nWord        : {display_word(word, guessed)}")
        print(f"Wrong left  : {settings['wrong'] - wrong}    Hints left: {hints_left}")

        move, value = get_guess(guessed)
        if move == "eof":
            return "quit"
        if move == "quit":
            print("\nQuitting this round.")
            return "quit"

        if move == "hint":
            if hints_left <= 0:
                print("You have no hints left.")
                continue
            unguessed = [ch for ch in set(word) if ch not in guessed]
            if not unguessed:
                continue
            revealed = random.choice(unguessed)
            hints_left -= 1
            guessed.add(revealed)
            print(f"Hint: '{revealed}' is in the word (this costs 1 wrong guess).")
            wrong += 1
            continue

        # Regular letter guess
        guessed.add(value)
        if value in word:
            print(f"Good! '{value}' is in the word.")
            if all(ch in guessed for ch in word):
                print("\n" + hangman_art(wrong))
                print(f"\nWord: {word}")
                print("\n*** CONGRATULATIONS - YOU WON! ***")
                return "win"
        else:
            wrong_letters[value] += 1
            wrong += 1
            print(f"Sorry, '{value}' is NOT in the word.")

    print("\n" + hangman_art(wrong))
    print(f"\nWord: {word}")
    print("\n*** GAME OVER - YOU LOSE! ***")

    if wrong_letters:
        top = ", ".join(letter for letter, _ in wrong_letters.most_common(3))
        print(f"Most-missed letters this round: {top}")

    return "lose"


def show_stats(stats):
    """Print the running stats table."""
    print("\n" + "-" * 34)
    print("         YOUR STATISTICS")
    print("-" * 34)
    played = stats["games"]
    win_rate = (stats["wins"] / played * 100) if played else 0.0
    print(f"Games played : {played}")
    print(f"Wins         : {stats['wins']}")
    print(f"Losses       : {stats['losses']}")
    print(f"Win rate     : {win_rate:.1f}%")
    print(f"Current win streak : {stats['streak']}")
    print(f"Best win streak    : {stats['best_streak']}")
    print(f"Hints used   : {stats['hints_used']}")
    print("-" * 34)


def choose_difficulty():
    """Let the player pick a difficulty. Returns the menu key or None."""
    keys = list(DIFFICULTY.keys())
    print("\nChoose difficulty:")
    for i, key in enumerate(keys, 1):
        settings = DIFFICULTY[key]
        print(f"  {i} - {key}  ({settings['wrong']} wrong guesses)")
    choice = ask("\nEnter 1-4 (or 'q' to go back): ")
    if choice is None or choice.lower() in ("q", "quit", "exit"):
        return None
    if choice.isdigit() and 1 <= int(choice) <= len(keys):
        return keys[int(choice) - 1]
    print("Invalid choice.")
    return choose_difficulty()


def choose_category():
    """Let the player pick a word category. Returns the category or None."""
    keys = list(WORD_BANK.keys())
    print("\nChoose a category:")
    print("  0 - Any category")
    for i, key in enumerate(keys, 1):
        print(f"  {i} - {key}")
    choice = ask("\nEnter 0-4 (or 'q' to go back): ")
    if choice is None or choice.lower() in ("q", "quit", "exit"):
        return None
    if choice == "0":
        return "any"
    if choice.isdigit() and 1 <= int(choice) <= len(keys):
        return keys[int(choice) - 1]
    print("Invalid choice.")
    return choose_category()


def main():
    stats = load_stats()

    while True:
        clear_screen()
        print("=" * 52)
        print("             THE HANGMAN GAME")
        print("=" * 52)
        print("1. Play a game")
        print("2. View statistics")
        print("3. Reset statistics")
        print("0. Exit")
        print("=" * 52)

        choice = ask("\nChoose an option: ")
        if choice is None:
            break

        if choice == "1":
            difficulty = choose_difficulty()
            if difficulty is None:
                continue
            category = choose_category()
            if category is None:
                continue

            result = play_round(difficulty, category)

            if result == "quit":
                continue
            stats["games"] += 1
            if result == "win":
                stats["wins"] += 1
                stats["streak"] += 1
                stats["best_streak"] = max(stats["best_streak"], stats["streak"])
            else:
                stats["losses"] += 1
                stats["streak"] = 0
            save_stats(stats)

            print(f"\nScore -> Wins: {stats['wins']}   Losses: {stats['losses']}   "
                  f"Streak: {stats['streak']}")
            again = ask("Play another game? (yes/no): ")
            if again is None or again.strip().lower() not in ("yes", "y"):
                continue

        elif choice == "2":
            show_stats(stats)
            ask("\nPress Enter to continue...")

        elif choice == "3":
            confirm = ask("Reset all statistics? This cannot be undone (yes/no): ")
            if confirm and confirm.strip().lower() in ("yes", "y"):
                stats = {"games": 0, "wins": 0, "losses": 0,
                         "streak": 0, "best_streak": 0, "hints_used": 0}
                save_stats(stats)
                print("Statistics reset.")
            ask("\nPress Enter to continue...")

        elif choice == "0":
            show_stats(stats)
            print("\nThanks for playing! Goodbye.")
            break

        else:
            print("Invalid choice. Please enter 0, 1, 2 or 3.")


if __name__ == "__main__":
    main()
