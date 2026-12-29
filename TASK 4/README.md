# TASK 4 — Basic Chatbot

A fully working, **rule-based chatbot** written in pure Python.

## How to run

```bash
python3 chatbot.py
```

No dependencies, no installs, **no AI/API calls** — pure if-elif rules.

## What it does

- Handles the required inputs: `hello`, `how are you`, `bye`
- Recognises many more patterns: greetings, thanks, name, hobbies, age,
  weather, jokes, who-are-you, help, yes/no
- **Remembers your name** — tell it `my name is Alex` and it uses the name
  in later replies, and answers `what is my name`
- Case-insensitive, ignores punctuation
- Answers questions naturally
- Handles unknown input with a helpful fallback
- Ends cleanly on `bye` / `quit` / `exit` (or Ctrl+C / Ctrl+D)

## Key concepts used

`if-elif`, functions, loops, input/output, dictionaries.

## Sample run

```
You: hello
Chatbot: Hey! Good to hear from you.
You: my name is alex
Chatbot: Nice to meet you, Alex! How can I help you today?
You: how are you
Chatbot: I'm good, thanks! What about you?
You: bye
Chatbot: Goodbye! Have a great day!
```
