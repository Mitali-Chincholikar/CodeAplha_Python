# TASK 1 — Hangman Game (Advanced)

A fully-featured, text-based **Hangman** game in pure Python.

## How to run

```bash
python3 hangman.py
```

No dependencies, no installs, no files or APIs needed to play.

## Features

- **4 difficulty levels**: Easy (8 wrong guesses), Medium (6), Hard (4),
  Expert (3), each also limiting word length
- **4 word categories** (Python & Programming, Tech & Computers, Animals,
  General Knowledge) plus an "any category" option
- **Hint system**: press `?` (or type `hint`) to reveal a letter — but each
  hint costs 1 wrong guess (risk/reward)
- Full **ASCII hangman drawing** that builds up stage by stage
- Input validation: rejects empty input, multi-character input, and
  repeated guesses
- **Mid-game quit** with `q`
- **Persistent stats**: games, wins, losses, win rate, current/best win
  streak, hints used — saved to `hangman_stats.json` and restored next launch
- **Letter-frequency report** showing your most-missed letters after a loss

## Key concepts used

`random`, `while` loop, `if-elif`, strings, lists, dictionaries,
`json` file handling.

## Controls

| Input | Action |
|-------|--------|
| a letter | Guess that letter |
| `?` or `hint` | Use a hint (reveals a letter, costs 1 wrong guess) |
| `q` | Quit the current round |
