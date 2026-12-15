# Flashcard Maker

A web app that turns any topic into study flashcards using an LLM. Type a topic, choose how many cards and how hard they should be, then study them one at a time. Save decks and load them again later.

Built from scratch as a beginner project with Python, Streamlit, and the Gemini API.

![Study mode](screenshots/study_mode.png)

## Features

- Generate flashcards on any topic using Google's Gemini API
- Choose the number of cards (3 to 15) and the difficulty (Beginner, Intermediate, Advanced)
- Study mode: one large card at a time, with a progress bar, Flip, Previous, and Next
- "All cards" tab to see the whole deck at once
- Save decks as JSON files and load them from the sidebar (saving never overwrites an existing deck)
- Friendly error messages for rate limits, a bad API key, and network problems
- Custom theme

## Tech used

- Python 3.11
- Streamlit (the web UI)
- Gemini API via the `google-genai` library
- `python-dotenv`

## How to run it

1. Clone the repo and open the folder.
2. Create and activate a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac: `python3 -m venv venv` then `source venv/bin/activate`
3. Install the packages:
   ```
   pip install -r requirements.txt
   ```
4. Get a free API key from [Google AI Studio](https://aistudio.google.com).
5. Create a file named `.env` in the project root containing:
   ```
   GEMINI_API_KEY=your-key-here
   ```
6. (Optional) Check that your key works:
   ```
   python check_gemini.py
   ```
7. Start the app:
   ```
   streamlit run app.py
   ```

## Project structure

- `app.py`: the Streamlit app (page layout and flow)
- `flashcard_generator.py`: builds the prompt, calls Gemini, and checks the reply
- `deck_storage.py`: saves and loads decks as JSON files
- `card_view.py`: draws the flashcard
- `check_gemini.py`: a small script to check the API key works
- `.streamlit/config.toml`: the app's colour theme
- `screenshots/`: images used in this README
- `decks/`: saved decks (ignored by Git)

## Notes

- The free Gemini tier has rate limits. If you hit one, the app tells you to wait a minute.
- Model names change over time. If the app reports that the model is unavailable, update `MODEL` in `flashcard_generator.py`.
