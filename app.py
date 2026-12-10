import os
import json
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load the API key from .env and create the Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# Make a place in memory for our cards (only the first time the app runs)
if "cards" not in st.session_state:
    st.session_state.cards = []

st.title("Flashcard Maker")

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
            # Save the new cards in memory instead of showing them right away
            st.session_state.cards = json.loads(response.text)
        except json.JSONDecodeError:
            st.error("Gemini's reply wasn't valid JSON. Try again.")
            st.stop()

# Show whatever cards are in memory (this runs on every re-run)
for number, card in enumerate(st.session_state.cards, start=1):
    with st.expander(f"Card {number}: {card['question']}"):
        st.write(card["answer"])