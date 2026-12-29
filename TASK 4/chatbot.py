"""
TASK 4 - Basic Chatbot (CodeAlpha)

A fully working rule-based chatbot.

Features (beyond the basic requirements):
- Handles the required inputs: "hello", "how are you", "bye"
- Recognises many more common patterns: greetings, thanks, name,
  age, hobbies, weather, help, jokes, who are you, etc.
- Remembers the user's name and uses it in replies (memory)
- Case-insensitive matching, ignores extra punctuation
- Detects questions (ends with ?) and answers them naturally
- Handles unknown input with a helpful fallback
- "quit" / "exit" / "bye" all end the conversation cleanly

Key concepts: if-elif, functions, loops, input/output, dictionaries.
No third-party libraries, no AI/API calls - purely rule-based.
Run:  python3 chatbot.py
"""

import random
import re


def normalize(text):
    """Lowercase the input and strip punctuation so matching is easy."""
    text = text.lower()
    text = re.sub(r"[!?.,;:'\"()\[\]]", "", text)
    return text.strip()


def remember_name(text, state):
    """Extract the user's name from phrases like 'my name is ____'."""
    match = re.search(r"(?:my name is|i am|im|i'm|call me)\s+([a-z]+)", text)
    if match:
        name = match.group(1).capitalize()
        if name not in ("fine", "good", "great", "ok", "okay", "here", "back"):
            state["name"] = name
            return True
    return False


def get_reply(text, state):
    """
    Return a reply for the given (normalized) input.

    `state` is a dict that keeps the user's name between messages.
    """
    # Remember the user's name if they tell us
    if remember_name(text, state):
        name = state.get("name", "there")
        return f"Nice to meet you, {name}! How can I help you today?"

    user_name = state.get("name")

    # Greetings
    if any(word in text for word in ("hello", "hi", "hey", "hola", "greetings")):
        if user_name:
            return f"Hello, {user_name}! Great to see you."
        return random.choice([
            "Hi there!",
            "Hello! How can I help you?",
            "Hey! Good to hear from you.",
        ])

    # How are you
    if "how are you" in text or text in ("how do you do", "how's it going", "how are u"):
        return random.choice([
            "I'm fine, thanks! How about you?",
            "I'm doing great! Thanks for asking.",
            "I'm good, thanks! What about you?",
        ])

    # Farewell
    if any(word in text for word in ("bye", "goodbye", "see you", "see ya", "good night")):
        return "Goodbye! Have a great day!"

    # Thanks
    if any(word in text for word in ("thank", "thanks", "thx")):
        return random.choice([
            "You're welcome!",
            "Anytime!",
            "No problem at all.",
        ])

    # Who are you
    if "who are you" in text or "what are you" in text:
        return ("I'm a rule-based chatbot built for the CodeAlpha internship. "
                "I follow simple rules to chat with you.")

    # Name question
    if "what is my name" in text or "whats my name" in text or "what's my name" in text:
        if user_name:
            return f"Your name is {user_name}!"
        return "I don't know your name yet. Tell me with 'my name is ...'."

    # Hobbies
    if "hobby" in text or "hobbies" in text or "what do you like" in text:
        return ("I like helping people with Python, answering questions, "
                "and learning new things!")

    # Age
    if "how old" in text or "your age" in text:
        return "I'm a chatbot, so I don't really have an age - I was just born in code!"

    # Weather
    if "weather" in text or "how is it" in text:
        return ("I can't check the sky, but I hope the weather is nice "
                "where you are!")

    # Jokes
    if "joke" in text:
        return random.choice([
            "Why do programmers prefer dark mode? Because light attracts bugs!",
            "Why did the Python developer break up with Java? Too many semicolons.",
            "How many programmers does it take to change a light bulb? None - that's a hardware problem.",
        ])

    # Help
    if "help" in text or "what can you do" in text:
        return ("I can chat with you! Try saying: hello, how are you, "
                "my name is Alex, tell me a joke, who are you, or bye.")

    # Yes / no
    if text in ("yes", "yeah", "yep", "sure"):
        return "Great! Tell me more."
    if text in ("no", "nope", "nah"):
        return "No problem. Anything else I can help with?"

    # Question handling (catch-all for anything ending in ?)
    if text.endswith("?"):
        return ("That's a good question! As a simple rule-based bot I may not "
                "know the answer, but I'm happy to chat about Python or try again.")

    # Empty input
    if not text:
        return "I didn't catch that. Type something and I'll reply!"

    # Fallback for anything else
    return random.choice([
        "I'm not sure I understand. Try 'help' to see what I can do.",
        "Interesting! Tell me more, or type 'help' to see what I can do.",
        "Hmm, I follow simple rules. Type 'help' to see what I understand.",
    ])


def main():
    print("=" * 45)
    print("      CODEALPHA BASIC CHATBOT")
    print("=" * 45)
    print("Type 'bye' to end the conversation.\n")

    state = {"name": None}

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        text = normalize(user_input)

        if any(word in text for word in ("bye", "goodbye", "quit", "exit")):
            print("Chatbot: Goodbye! Have a great day!")
            break

        reply = get_reply(text, state)
        print(f"Chatbot: {reply}")


if __name__ == "__main__":
    main()
