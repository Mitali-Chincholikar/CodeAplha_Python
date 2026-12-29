"""
TASK 4 - Basic Chatbot (Advanced)

A fully-featured, rule-based chatbot. 100% rule-based - no AI, no API,
no external dependencies. Pure Python standard library.

Advanced features beyond the basic requirements:
- Weighted pattern-matching intent engine (regex rules, scores, ties)
- Rich intent coverage: greetings (time-aware), how-are-you, bye,
  thanks, name memory, who-are-you, hobbies, age, weather, jokes,
  help, yes/no, feelings
- Mini Python tutor: ask about print, loops, functions, variables,
  lists, dictionaries, classes, input, comments
- CodeAlpha knowledge base (internship tasks, perks, contacts)
- Slang/typo tolerance (u -> you, ur -> your, wanna -> want to...)
- Chat commands: /help /name /stats /joke /reset /quit
- Persistent stats: messages exchanged, unknown inputs, saved to JSON
- Contextual follow-up questions and a conversational, natural tone
- Clean EOF/Ctrl+C handling

Key concepts: if-elif, functions, loops, input/output, dictionaries,
regex, json file handling.
Run:  python3 chatbot.py
"""

import datetime
import json
import os
import random
import re

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STATS_FILE = os.path.join(SCRIPT_DIR, "chatbot_stats.json")

# Typo / slang tolerance before matching
SYNONYMS = {
    "u": "you", "ur": "your", "r": "are", "wanna": "want to",
    "gonna": "going to", "dunno": "don't know", "thx": "thanks",
    "bye": "bye", "gotta": "got to",
}

STOP_NAMES = {
    "fine", "good", "great", "ok", "okay", "well", "here", "back",
    "tired", "happy", "sad", "angry", "bored", "doing", "not",
    "sure", "looking", "trying",
}

# Each rule: name, weighted patterns, response variants, optional follow-up
RULES = [
    {
        "name": "greeting",
        "patterns": [
            (r"\b(hi|hello|hey|howdy|greetings|yo|hiya)\b", 3),
            (r"good\s+(morning|afternoon|evening|day)", 4),
        ],
        "responses": [
            "Hello! Great to see you. What can I do for you?",
            "Hi there! How's your day going?",
            "Hey! Nice to hear from you. What's on your mind?",
        ],
    },
    {
        "name": "how_are_you",
        "patterns": [
            (r"how\s+are\s+you", 4),
            (r"how(?:'s| is| do you feel)", 2),
            (r"how\s+do\s+you\s+do", 4),
        ],
        "responses": [
            "I'm fine, thanks! How about you?",
            "I'm doing great! Thanks for asking. How are you?",
            "I'm good! Always ready to chat. How are you doing?",
        ],
    },
    {
        "name": "bye",
        "patterns": [
            (r"\b(bye|goodbye|good\s?bye|see\s+you|see\s+ya|goodnight|good\s+night)\b", 5),
        ],
        "responses": [
            "Goodbye! Have a great day!",
            "See you later! Take care.",
            "Bye! Come back anytime.",
        ],
    },
    {
        "name": "thanks",
        "patterns": [
            (r"\b(thank|thanks|thx|appreciate\s+it)\b", 4),
        ],
        "responses": [
            "You're welcome!",
            "Anytime! Happy to help.",
            "No problem at all!",
        ],
    },
    {
        "name": "name_intro",
        "patterns": [
            (r"(?:my\s+name\s+is|i\s+am|i\s+m|im|call\s+me)\s+([a-z][a-z]+)", 5),
        ],
        "responses": [
            "Nice to meet you, {name}! What can I help you with?",
            "Great, {name}! How can I help you today?",
            "Hello {name}! Good to officially meet you.",
        ],
    },
    {
        "name": "name_ask",
        "patterns": [
            (r"what(?:'s|\s+is)?\s*my\s+name", 5),
            (r"who\s+am\s+i", 5),
        ],
        "responses": [
            "Your name is {name}!",
            "You're {name}, of course!",
        ],
    },
    {
        "name": "who_are_you",
        "patterns": [
            (r"who\s+are\s+you", 5),
            (r"what\s+are\s+you", 4),
        ],
        "responses": [
            "I'm a rule-based chatbot built for the CodeAlpha internship. "
            "I follow simple rules and patterns to chat with you.",
            "I'm CodeAlpha's rule-based chatbot. I might be simple, but "
            "I'm good at a proper conversation!",
        ],
    },
    {
        "name": "what_can_you_do",
        "patterns": [
            (r"what\s+can\s+you\s+do", 5),
            (r"help", 3),
            (r"what\s+do\s+you\s+(do|know)", 3),
        ],
        "responses": [
            "I can chat about all sorts of things! Try: hello, how are you, "
            "my name is Alex, tell me a joke, who are you, or ask me about Python.",
            "Here's what I understand: greetings, how-are-you, names, jokes, "
            "thanks, Python questions, and more. Type /help for the full list.",
        ],
    },
    {
        "name": "hobbies",
        "patterns": [
            (r"\b(hobby|hobbies)\b", 4),
            (r"what\s+do\s+you\s+(like|enjoy|do)\b", 4),
            (r"what\s+are\s+your\s+interests", 4),
        ],
        "responses": [
            "I love helping people with Python, answering questions, and "
            "learning new things!",
            "My hobby is chatting and helping with programming. What about you?",
        ],
    },
    {
        "name": "age",
        "patterns": [
            (r"how\s+old", 5),
            (r"your\s+age", 5),
        ],
        "responses": [
            "I'm a chatbot, so I don't really have an age - I was born in code!",
            "Age is just a number for bots. I was born the moment this script ran.",
        ],
    },
    {
        "name": "weather",
        "patterns": [
            (r"\bweather\b", 5),
            (r"how\s+is\s+(the|it)\b", 4),
        ],
        "responses": [
            "I can't peek at the sky, but I hope the weather is nice where you are!",
            "I don't have eyes for the sky, but I hope it's a lovely day out there.",
        ],
    },
    {
        "name": "joke",
        "patterns": [
            (r"\bjoke\b", 5),
        ],
        "responses": [
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the Python developer break up with Java? Too many semicolons.",
            "How many programmers does it change a light bulb? None - that's a hardware problem.",
            "Why do Python devs make great friends? They're excellent at handling exceptions!",
        ],
    },
    {
        "name": "feelings",
        "patterns": [
            (r"i\s+(am|'m|feel)\s+(sad|happy|angry|tired|bored|great|good|fine|ok|okay)", 5),
        ],
        "responses": [
            "I hear you. Thanks for sharing that with me.",
            "That's totally understandable. I'm here if you want to chat more.",
            "Hope things get better (or stay great) for you soon!",
        ],
    },
    {
        "name": "python_print",
        "patterns": [
            (r"\bprint\b", 5),
        ],
        "responses": [
            "print() sends output to the console. For example: "
            "print(\"Hello, CodeAlpha!\") - you can also format with "
            "f-strings: print(f\"Value: {x}\")",
        ],
    },
    {
        "name": "python_loops",
        "patterns": [
            (r"\b(loop|loops|for\s+loop|while\s+loop)\b", 5),
        ],
        "responses": [
            "Loops repeat code. 'for' walks through a collection: "
            "for i in range(5): print(i). 'while' repeats while a condition "
            "is True.",
        ],
    },
    {
        "name": "python_functions",
        "patterns": [
            (r"\b(functions?|def)\b", 5),
        ],
        "responses": [
            "Functions package reusable code. Define with 'def greet(name):' "
            "then call it as greet(\"Alex\"). They keep code organised and DRY.",
        ],
    },
    {
        "name": "python_variables",
        "patterns": [
            (r"\bvariables?\b", 5),
        ],
        "responses": [
            "Variables store values: name = \"Alex\", age = 20. Python figures "
            "out the type for you, and names must be valid identifiers.",
        ],
    },
    {
        "name": "python_lists",
        "patterns": [
            (r"\blists?\b", 5),
        ],
        "responses": [
            "Lists hold ordered items in square brackets: fruits = ['apple', "
            "'banana']. Add with fruits.append('orange'), and index with fruits[0].",
        ],
    },
    {
        "name": "python_dicts",
        "patterns": [
            (r"\b(dict|dictionar(?:y|ies))\b", 5),
        ],
        "responses": [
            "Dictionaries store key-value pairs in braces: "
            "stocks = {'AAPL': 180}. Access with stocks['AAPL'], change with "
            "stocks['AAPL'] = 185.",
        ],
    },
    {
        "name": "python_class",
        "patterns": [
            (r"\b(class(?:es)?|oop|object\s+oriented)\b", 5),
        ],
        "responses": [
            "Classes bundle data and behaviour: class Dog: with methods like "
            "def bark(self). Objects are instances of a class - the heart of "
            "OOP.",
        ],
    },
    {
        "name": "python_input",
        "patterns": [
            (r"\binput\b", 5),
        ],
        "responses": [
            "input() reads a line from the user and returns it as a string: "
            "name = input(\"Your name: \"). Always convert with int() or "
            "float() when you need numbers.",
        ],
    },
    {
        "name": "python_comment",
        "patterns": [
            (r"\bcomment", 5),
        ],
        "responses": [
            "Comments explain code and are ignored by Python. Use # for a "
            "single line: # this is a comment. Triple quotes ''' ''' work for "
            "multi-line notes and docstrings.",
        ],
    },
    {
        "name": "codealpha",
        "patterns": [
            (r"\b(codealpha)\b", 5),
            (r"\b(internship|certificate)\b", 4),
        ],
        "responses": [
            "CodeAlpha is a software development company running a Python "
            "internship. Tasks include a Hangman game, Stock Portfolio "
            "Tracker, automation scripts, and a chatbot - complete any 2 or 3 "
            "to earn the certificate.",
        ],
    },
    {
        "name": "yes",
        "patterns": [
            (r"^\s*(yes|yeah|yep|sure|of\s+course|ok)\b", 3),
        ],
        "responses": [
            "Great! Tell me more.",
            "Got it. What else?",
        ],
    },
    {
        "name": "no",
        "patterns": [
            (r"^\s*(no|nope|nah)\b", 3),
        ],
        "responses": [
            "No problem. Anything else I can help with?",
            "That's fine. I'm here whenever you want to chat.",
        ],
    },
]


def normalize(text):
    """Lowercase, strip punctuation, apply slang synonyms."""
    text = text.lower()
    text = re.sub(r"[!?.,;:'\"()\[\]]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    words = text.split()
    words = [SYNONYMS.get(w, w) for w in words]
    return " ".join(words)


def extract_name(text):
    """Pull the user's name out of 'my name is X' style phrases."""
    match = re.search(r"(?:my name is|i am|i m|im|call me)\s+([a-z][a-z]+)", text)
    if match:
        name = match.group(1)
        if name not in STOP_NAMES:
            return name.capitalize()
    return None


def pick_reply(text, state):
    """Score every rule and return the best-matching reply."""
    name = state.get("name")
    best_score = 0
    best_rules = []

    for rule in RULES:
        score = 0
        for pattern, weight in rule["patterns"]:
            if re.search(pattern, text):
                score += weight
        if score > best_score:
            best_score = score
            best_rules = [rule]
        elif score == best_score and score > 0:
            best_rules.append(rule)

    if not best_rules:
        return None

    rule = random.choice(best_rules)
    reply = random.choice(rule["responses"])

    # Substitute the remembered name where the reply expects it
    if rule["name"] in ("name_intro", "name_ask"):
        if rule["name"] == "name_intro":
            new_name = extract_name(text)
            if new_name:
                state["name"] = new_name
                name = new_name
        if name:
            reply = reply.replace("{name}", name)
        else:
            reply = reply.replace("{name}", "there")

    return reply


def time_based_greeting():
    """Return a time-appropriate greeting phrase."""
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning"
    if 12 <= hour < 18:
        return "Good afternoon"
    return "Good evening"


def load_stats():
    default = {"messages": 0, "unknown": 0, "sessions": 0}
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for key in default:
                if key in data and isinstance(data[key], int):
                    default[key] = data[key]
    except (OSError, ValueError):
        pass
    default["sessions"] += 1
    return default


def save_stats(stats):
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)
    except OSError:
        pass


def show_stats(stats):
    print("\n" + "-" * 32)
    print("           CHATBOT STATS")
    print("-" * 32)
    print(f"Messages received : {stats['messages']}")
    print(f"Unknown inputs    : {stats['unknown']}")
    print(f"Sessions started  : {stats['sessions']}")
    if stats["messages"]:
        rate = (1 - stats["unknown"] / stats["messages"]) * 100
        print(f"Understanding rate: {rate:.1f}%")
    print("-" * 32)


def show_help():
    print("""
CHATBOT COMMANDS (start a line with /):
  /help    - show this help
  /name    - show the name I remember for you
  /stats   - show chat statistics
  /joke    - tell a joke
  /reset   - reset your name and statistics
  /quit    - end the conversation

TRY SAYING:
  hello, how are you, my name is Alex, what is my name,
  tell me a joke, who are you, what are your hobbies,
  or ask me about: print, loops, functions, lists, dictionaries
""")


def handle_command(command, state, stats):
    """Handle a /command. Returns True if the bot should reply."""
    cmd = command.lower().strip()
    if cmd == "/help":
        show_help()
        return False
    if cmd == "/name":
        name = state.get("name")
        print(f"Chatbot: Your name is {name + '.' if name else 'not set yet.'}"
              " Tell me with 'my name is ...'.")
        return False
    if cmd == "/stats":
        show_stats(stats)
        return False
    if cmd == "/joke":
        print("Chatbot: " + random.choice([
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the Python developer break up with Java? Too many semicolons.",
            "How many programmers does it take to change a light bulb? None - that's a hardware problem.",
        ]))
        return False
    if cmd == "/reset":
        if state.get("name") or stats["messages"]:
            state["name"] = None
            stats["messages"] = 0
            stats["unknown"] = 0
            save_stats(stats)
            print("Chatbot: Memory and statistics reset.")
        else:
            print("Chatbot: Nothing to reset.")
        return False
    if cmd in ("/quit", "/exit", "/bye"):
        return None  # signals exit
    print(f"Chatbot: Unknown command '{command}'. Type /help to see commands.")
    return False


def main():
    stats = load_stats()
    state = {"name": None}

    print("=" * 52)
    print("             CODEALPHA CHATBOT")
    print("=" * 52)
    print("Rule-based conversation bot. Type /help for commands,")
    print("or 'bye' to end the chat.\n")

    while True:
        try:
            raw = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye!")
            break

        if not raw:
            continue

        stats["messages"] += 1

        if raw.startswith("/"):
            result = handle_command(raw, state, stats)
            if result is None:
                print("Chatbot: Goodbye! Have a great day!")
                save_stats(stats)
                break
            continue

        text = normalize(raw)

        if re.search(r"\b(bye|goodbye|quit|exit)\b", text):
            print("Chatbot: Goodbye! Have a great day!")
            save_stats(stats)
            break

        reply = pick_reply(text, state)
        if reply is None:
            stats["unknown"] += 1
            reply = random.choice([
                "I'm not sure I understand that. Type /help to see what I can do.",
                "Interesting! I follow simple rules - type /help to see what I understand.",
                "Hmm, I didn't catch that one. Try /help to see what I can talk about.",
            ])

        # Time-aware flavour for greetings
        if re.search(r"\b(hi|hello|hey|howdy|greetings)\b", text) and not state.get("name"):
            reply = f"{time_based_greeting()}! {reply}"

        print(f"Chatbot: {reply}")

    show_stats(stats)
    save_stats(stats)
    print("Thanks for chatting! Goodbye.")


if __name__ == "__main__":
    main()
