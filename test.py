from dotenv import load_dotenv
from google import genai

load_dotenv(".env")  # reads GEMINI_API_KEY

MODEL = "gemini-3.5-flash-lite"

client = genai.Client()
response = client.models.generate_content(
    model=MODEL,
    contents="Explain how AI works in a few words",
)
print(response.text)
