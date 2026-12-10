import os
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
        prompt = f"Make 5 flashcards about {topic}. Each card has a question and a short answer."

        with st.spinner("Thinking..."):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt,
            )

        st.write(response.text)