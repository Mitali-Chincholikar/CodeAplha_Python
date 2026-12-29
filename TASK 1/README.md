# TASK 1 — Hangman Game

A fully working, text-based **Hangman** game written in pure Python.

## How to run

```bash
python3 hangman.py
```

No dependencies, no installs, no files or APIs needed.

## What it does

- Picks a random word from a list of 12 predefined words
- Player guesses one letter at a time
- **6 wrong guesses** allowed, shown with an ASCII hangman drawing
- Shows the word with guessed/unknown letters, and wrong guesses remaining
- Rejects invalid input: numbers, multi-character input, repeated letters
- Keeps a running score (wins / losses) across rounds
- Asks to play again after each round

## Key concepts used

`random`, `while` loop, `if-else`, strings, lists.

## Sample run

```
Word: _ _ o _ _ a m m _ n _
Wrong guesses left: 3

Guess a letter: m
Good! 'm' is in the word.
```
