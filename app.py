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

st.title("Flashcard Maker")

if "save_message" in st.session_state:
    st.success(st.session_state.save_message)
    del st.session_state.save_message


st.sidebar.header("Saved decks")
saved__files = [f for f in os.listdir(SAVE_FOLDER) if f.endswith(".json")]

if saved__files:
    chosen = st.sidebar.selectbox("Pick a deck", saved__files)
    if st.sidebar.button("Load deck"):
        with open(os.path.join(SAVE_FOLDER, chosen), "r", encoding="utf-8") as f:
            st.session_state.cards = json.load(f)
        st.session_state.deck_topic = chosen.replace(".json", "")
else:
    st.sidebar.write("No saved decks yet.")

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
        except json.JSONDecodeError:
            st.error("Gemini's reply wasn't valid JSON. Try again.")
            st.stop()

# Show whatever cards are in memory (this runs on every re-run)
for number, card in enumerate(st.session_state.cards, start=1):
    with st.expander(f"Card {number}: {card['question']}"):
        st.write(card["answer"])

# Only show the save button if there are cards to save
if st.session_state.cards:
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
        st.rerun()