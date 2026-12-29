# TASK 4 — Basic Chatbot (Advanced)

A fully-featured, **rule-based** chatbot. 100% rule-based — no AI, no
API, no external dependencies. Pure Python standard library.

## How to run

```bash
python3 chatbot.py
```

## Features

- **Weighted pattern-matching intent engine**: each rule has regex
  patterns with weights; the highest-scoring rule wins (ties broken
  randomly), so replies feel natural and varied
- **All required inputs**: `hello`, `how are you`, `bye`
- **Rich intent coverage**: greetings (time-aware: morning/afternoon/
  evening), thanks, who-are-you, hobbies, age, weather, jokes, help,
  yes/no, feelings
- **Name memory**: `my name is Alex`, `i'm Alex`, `call me Alex` — the
  bot remembers the name and uses it in later replies and answers
  `what is my name`; it also correctly ignores `i am fine`
- **Slang/typo tolerance**: `ur` → `your`, `u` → `you`, `wanna` →
  `want to`, `gonna` → `going to`, punctuation stripped, case-insensitive
- **Mini Python tutor**: ask about `print`, loops, functions, variables,
  lists, dictionaries, classes, `input`, comments
- **CodeAlpha knowledge base**: internship tasks, certificate criteria
- **Chat commands**: `/help`, `/name`, `/stats`, `/joke`, `/reset`,
  `/quit`
- **Persistent stats**: messages received, unknown inputs, sessions,
  understanding rate — saved to `chatbot_stats.json`
- Handles unknown input with a helpful fallback and clean EOF/Ctrl+C
  exit

## Key concepts used

`if-elif`, functions, loops, input/output, dictionaries, `re`, `json`
file handling.

## Sample run

```
You: hello
Chatbot: Good afternoon! Hello! Great to see you. What can I do for you?
You: my name is alex
Chatbot: Nice to meet you, Alex! What can I help you with?
You: how are you
Chatbot: I'm fine, thanks! How about you?
You: tell me a joke
Chatbot: Why do programmers prefer dark mode? Because light attracts bugs!
You: bye
Chatbot: Goodbye! Have a great day!
```
