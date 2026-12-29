"""
TASK 1 - Hangman Game (CodeAlpha)

A fully working, text-based Hangman game.

Features (beyond the basic requirements):
- 12 predefined words to choose from
- 6 wrong guesses allowed (as required), with a proper ASCII hangman
- Rejects invalid input: numbers, empty input, multi-character input,
  and letters already guessed
- Tracks guessed letters, win/loss, and a running score across rounds
- Asks to play again after each round

Key concepts: random, while loop, if-else, strings, lists.
No third-party libraries, no files or APIs needed.
Run:  python3 hangman.py
"""

import random
import os

# Small predefined word list (no file or API needed)
WORDS = [
    "python",
    "hangman",
    "keyboard",
    "developer",
    "algorithm",
    "variable",
    "function",
    "dictionary",
    "challenge",
    "internship",
    "codealpha",
    "programming",
]

MAX_WRONG_GUESSES = 6

# ASCII art for each stage: 0 = no wrong guesses ... 6 = game over
HANGMAN_STAGES = [
    """
      --------
      |      |
      |
      |
      |
      |
      |
     """,
    """
      --------
      |      |
      |      O
      |
      |
      |
      |
     """,
    """
      --------
      |      |
      |      O
      |      |
      |
      |
      |
     """,
    """
      --------
      |      |
      |      O
      |      |
      |     /
      |
      |
     """,
    """
      --------
      |      |
      |      O
      |      |
      |     / \\
      |
      |
     """,
    """
      --------
      |      |
      |      O
      |      |
      |     / \\
      |     |
      |
     """,
    """
      --------
      |      |
      |      O
      |      |
      |     / \\
      |     |
      |    /
     """,
]


def clear_screen():
    """Clear the console between rounds for a clean look."""
    os.system("cls" if os.name == "nt" else "clear")


def display_word(word, guessed_letters):
    """Return the word with unguessed letters replaced by underscores."""
    return " ".join(letter if letter in guessed_letters else "_" for letter in word)


def get_valid_guess(guessed_letters):
    """
    Keep asking for input until the user gives one valid letter.

    Returns a single lowercase letter that has not been guessed yet,
    or None if the input stream is closed (Ctrl+D / Ctrl+C / piped EOF).
    """
    while True:
        try:
            guess = input("\nGuess a letter: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Exiting the game.")
            return None

        if not guess:
            print("Please enter a letter.")
        elif len(guess) != 1 or not guess.isalpha():
            print("Please enter ONE letter only (a-z).")
        elif guess in guessed_letters:
            print(f"You already guessed '{guess}'. Try a different letter.")
        else:
            return guess


def play_round():
    """Play one full round of Hangman. Returns True if the player won."""
    word = random.choice(WORDS)
    guessed_letters = set()
    wrong_guesses = 0

    print("=" * 45)
    print("        WELCOME TO THE HANGMAN GAME")
    print("=" * 45)
    print(f"The word has {len(word)} letters.")
    print(f"You have {MAX_WRONG_GUESSES} wrong guesses. Good luck!\n")

    while wrong_guesses < MAX_WRONG_GUESSES:
        print(HANGMAN_STAGES[wrong_guesses])
        print(f"\nWord: {display_word(word, guessed_letters)}")
        print(f"Wrong guesses left: {MAX_WRONG_GUESSES - wrong_guesses}")

        guess = get_valid_guess(guessed_letters)
        if guess is None:
            return False
        guessed_letters.add(guess)

        if guess in word:
            print(f"Good! '{guess}' is in the word.")
            if all(letter in guessed_letters for letter in word):
                print(f"\n{HANGMAN_STAGES[wrong_guesses]}")
                print(f"Word: {word}")
                print("\n*** YOU WON! ***")
                return True
        else:
            wrong_guesses += 1
            print(f"Sorry, '{guess}' is NOT in the word.")

    print(HANGMAN_STAGES[wrong_guesses])
    print(f"\nWord: {word}")
    print("\n*** GAME OVER - YOU LOSE! ***")
    return False


def main():
    wins = 0
    losses = 0

    while True:
        clear_screen()
        if wins or losses:
            print(f"Score -> Wins: {wins}   Losses: {losses}")

        won = play_round()
        if won:
            wins += 1
        else:
            losses += 1

        try:
            play_again = input("\nDo you want to play again? (yes/no): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            play_again = "no"
        if play_again not in ("yes", "y"):
            print(f"\nFinal score -> Wins: {wins}   Losses: {losses}")
            print("Thanks for playing! Goodbye.")
            break


if __name__ == "__main__":
    main()
