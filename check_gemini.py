import os
from dotenv import load_dotenv
from google import genai

# Read the .env file so our key becomes available
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Create a client: the object that talks to Gemini for us
client = genai.Client(api_key=api_key)

# Send a prompt and get a response back
response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Say hello in one short sentence.",
)

print(response.text)