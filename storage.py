import os
import json

SAVE_FOLDER = "decks"
os.makedirs(SAVE_FOLDER, exist_ok=True)


def list_decks():
    """Return the file names of all saved decks."""
    return [f for f in os.listdir(SAVE_FOLDER) if f.endswith(".json")]


def load_deck(filename):
    """Read a saved deck and return its list of cards."""
    with open(os.path.join(SAVE_FOLDER, filename), "r", encoding="utf-8") as f:
        return json.load(f)


def save_deck(topic, cards):
    """Save cards to a file named after the topic. Return the file path."""
    # Keep only letters, numbers, spaces, - and _ so the name is safe
    name = "".join(c for c in topic if c.isalnum() or c in " -_").strip()
    if name == "":
        name = "deck"

    path = os.path.join(SAVE_FOLDER, name + ".json")

    # If a deck with this name already exists, add a number instead of overwriting
    count = 2
    while os.path.exists(path):
        path = os.path.join(SAVE_FOLDER, f"{name} ({count}).json")
        count += 1

    with open(path, "w", encoding="utf-8") as f:
        json.dump(cards, f, indent=2)
    return path