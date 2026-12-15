import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import errors

# Load the API key from .env and create the Gemini client
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"


class FlashcardError(Exception):
    """An error with a friendly message that is safe to show to the user."""


# Extra instructions that change depending on the difficulty chosen
DIFFICULTY_NOTES = {
    "Beginner": "Assume no prior knowledge. Use plain language and define key terms.",
    "Intermediate": "Assume basic familiarity. Focus on how and why things work.",
    "Advanced": "Assume a solid background. Include nuance, edge cases, and trade-offs.",
}


def clean_cards(data):
    """Check Gemini's reply and keep only cards that have a question and an answer."""
    if not isinstance(data, list):
        raise ValueError("Gemini did not return a list of cards.")

    cards = []
    for item in data:
        if not isinstance(item, dict):
            continue
        question = str(item.get("question", "")).strip()
        answer = str(item.get("answer", "")).strip()
        if question and answer:
            cards.append({"question": question, "answer": answer})

    if not cards:
        raise ValueError("No valid cards found in Gemini's reply.")
    return cards


def generate_flashcards(topic, num_cards=5, difficulty="Beginner"):
    """Ask Gemini for flashcards on a topic and return them as a list of dicts."""
    prompt = f"""You are a helpful tutor creating study flashcards.

Topic: {topic}
Difficulty: {difficulty}. {DIFFICULTY_NOTES[difficulty]}
Number of cards: {num_cards}

Rules:
- Each card tests exactly one idea.
- Questions are clear and specific. Avoid yes/no questions.
- Answers are accurate and 1-2 sentences long.
- Cover different parts of the topic. No duplicate or overlapping cards.

Return a JSON list of {num_cards} items. Each item has exactly two keys:
"question" and "answer"."""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        return clean_cards(json.loads(response.text))

    except errors.ClientError as e:
        if e.code == 429:
            raise FlashcardError(
                "You've hit the free-tier limit. Wait a minute and try again."
            )
        if e.code == 404:
            raise FlashcardError(
                "The AI model is no longer available. The model name in llm.py needs updating."
            )
        if e.code in (400, 401, 403):
            raise FlashcardError(
                "Gemini rejected the request. Check your API key in the .env file."
            )
        raise FlashcardError(f"Gemini rejected the request (error {e.code}).")

    except errors.ServerError:
        raise FlashcardError("Gemini is having trouble right now. Try again in a moment.")

    except ValueError:
        raise FlashcardError("Couldn't read Gemini's reply. Please try again.")

    except Exception:
        raise FlashcardError(
            "Couldn't reach Gemini. Check your internet connection and try again."
        )