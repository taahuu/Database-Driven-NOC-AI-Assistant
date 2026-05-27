from google import genai
from app.config import settings

# Initialize the Gemini client using the SDK
# Fallback to a dummy key to prevent construction failures during unit test execution
api_key = settings.GEMINI_API_KEY or "DUMMY_API_KEY_FOR_TESTING"
client: genai.Client = genai.Client(
    api_key=api_key
)

# Standard model definition
GEMINI_MODEL = "gemini-2.5-flash"
