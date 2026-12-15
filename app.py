import os
import json
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load the API key from .env and create the Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Folder where saved decks will go (created if it doesn't exist)
SAVE_FOLDER = "decks"
os.makedirs(SAVE_FOLDER, exist_ok=True)

# Memory that survives re-runs (only set the first time the app runs)
if "cards" not in st.session_state:
    st.session_state.cards = []
if "deck_topic" not in st.session_state:
    st.session_state.deck_topic = ""
if "card_index" not in st.session_state:
    st.session_state.card_index = 0
if "show_answer" not in st.session_state:
    st.session_state.show_answer = False
if "unsaved" not in st.session_state:
    st.session_state.unsaved = False


# ---------- Button actions for study mode ----------
def next_card():
    if st.session_state.card_index < len(st.session_state.cards) - 1:
        st.session_state.card_index += 1
        st.session_state.show_answer = False


def previous_card():
    if st.session_state.card_index > 0:
        st.session_state.card_index -= 1
        st.session_state.show_answer = False


def flip_card():
    st.session_state.show_answer = not st.session_state.show_answer


st.title("Flashcard Maker")

# Show a "saved" message left over from before the re-run
if "save_message" in st.session_state:
    st.success(st.session_state.save_message)
    del st.session_state.save_message

# ---------- Sidebar: load a saved deck ----------
st.sidebar.header("Saved decks")
saved_files = [f for f in os.listdir(SAVE_FOLDER) if f.endswith(".json")]

if saved_files:
    chosen = st.sidebar.selectbox("Pick a deck", saved_files)
    if st.sidebar.button("Load deck"):
        with open(os.path.join(SAVE_FOLDER, chosen), "r", encoding="utf-8") as f:
            st.session_state.cards = json.load(f)
        st.session_state.deck_topic = chosen.replace(".json", "")
        st.session_state.card_index = 0
        st.session_state.show_answer = False
        st.session_state.unsaved = False
else:
    st.sidebar.write("No saved decks yet.")

# ---------- Main page: make new flashcards ----------
topic = st.text_input("What topic do you want to study?")

if st.button("Make flashcards"):
    if topic.strip() == "":
        st.warning("Please type a topic first.")
    else:
        prompt = f"""Make 5 flashcards about {topic}.
Return a JSON list. Each item must have exactly two keys: "question" and "answer".
Keep each answer short and clear."""

        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )

        try:
            st.session_state.cards = json.loads(response.text)
            st.session_state.deck_topic = topic
            st.session_state.card_index = 0
            st.session_state.show_answer = False
            st.session_state.unsaved = True
        except json.JSONDecodeError:
            st.error("Gemini's reply wasn't valid JSON. Try again.")
            st.stop()

# ---------- Show the cards in two tabs ----------
tab_study, tab_all = st.tabs(["Study", "All cards"])

with tab_study:
    if not st.session_state.cards:
        st.info("Make or load a deck to start studying.")
    else:
        total = len(st.session_state.cards)
        index = st.session_state.card_index
        card = st.session_state.cards[index]

        st.write(f"Card {index + 1} of {total}")
        st.subheader(card["question"])

        if st.session_state.show_answer:
            st.write(card["answer"])

        col1, col2, col3 = st.columns(3)
        col1.button("Previous", on_click=previous_card, disabled=(index == 0))
        col2.button("Show / hide answer", on_click=flip_card)
        col3.button("Next", on_click=next_card, disabled=(index == total - 1))

with tab_all:
    for number, card in enumerate(st.session_state.cards, start=1):
        with st.expander(f"Card {number}: {card['question']}"):
            st.write(card["answer"])

# Only show the save button if there are cards to save
if st.session_state.cards and st.session_state.unsaved:
    if st.button("Save this deck"):
        # Build a safe file name: keep only letters, numbers, spaces, - and _
        name = "".join(
            c for c in st.session_state.deck_topic if c.isalnum() or c in " -_"
        ).strip()
        if name == "":
            name = "deck"

        filename = os.path.join(SAVE_FOLDER, name + ".json")
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(st.session_state.cards, f, indent=2)

        st.session_state.save_message = f"Saved to {filename}"
        st.session_state.unsaved = False
        st.rerun()