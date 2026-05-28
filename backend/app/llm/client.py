from openai import AsyncOpenAI
from app.config import settings

# Initialize the OpenAI client using the SDK
# Fallback to a dummy key to prevent construction failures during unit test execution
api_key = settings.OPENAI_API_KEY or "DUMMY_API_KEY_FOR_TESTING"
client: AsyncOpenAI = AsyncOpenAI(
    api_key=api_key
)

# Standard model definition
OPENAI_MODEL = "gpt-4o-mini"
