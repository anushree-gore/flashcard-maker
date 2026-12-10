import os
import json
import streamlit as st
from dotenv import load_dotenv
from google import genai

# Load the API key from .env and create the Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

st.title("Flashcard Maker")

topic = st.text_input("What topic do you want to study?")

if st.button("Make flashcards"):
    if topic.strip() == "":
        st.warning("Please type a topic first.")
    else:
        prompt = f"""Make 10 flashcards about {topic}.
Return a JSON list. Each item must have exactly two keys: "question" and "answer".
Keep each answer short and clear."""

        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )

        try:
            cards = json.loads(response.text)
        except json.JSONDecodeError:
            st.error("Gemini's reply wasn't valid JSON. Try again.")
            st.stop()

        for number, card in enumerate(cards, start=1):
            with st.expander(f"Card {number}: {card['question']}"):
                st.write(card["answer"])