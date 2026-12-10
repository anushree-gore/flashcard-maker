import streamlit as st

st.title("Flashcard Maker!")

topic = st.text_input("What topic do you want to study?")

if st.button("Make flashcards") : st.write(f"You choose: {topic}")