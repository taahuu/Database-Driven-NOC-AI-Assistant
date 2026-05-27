import json
from typing import Dict, Any
from google.genai import types
from app.llm.client import client, GEMINI_MODEL
from app.llm.prompts import INTENT_EXTRACTION_PROMPT

async def extract_intent(user_question: str) -> Dict[str, Any]:
    """
    Call 1 of the pipeline: Asynchronously send the user question to Gemini
    with temperature=0.0 and response_mime_type="application/json" to parse
    the query into a structured intent and filter parameters.
    """
    try:
        response = await client.aio.models.generate_content(
            model=GEMINI_MODEL,
            contents=user_question,
            config=types.GenerateContentConfig(
                system_instruction=INTENT_EXTRACTION_PROMPT,
                temperature=0.0,
                response_mime_type="application/json",
            )
        )
        
        # Parse the JSON response
        text_content = response.text or "{}"
        parsed_json = json.loads(text_content.strip())
        
        # Enforce basic keys exist
        if "intent" not in parsed_json:
            parsed_json["intent"] = "out_of_scope"
        if "filters" not in parsed_json:
            parsed_json["filters"] = {}
            
        return parsed_json
        
    except Exception as e:
        # Fall back to out_of_scope on any LLM or parsing errors
        print(f"Error during Gemini intent extraction: {e}")
        return {
            "intent": "out_of_scope",
            "filters": {},
            "error": str(e)
        }
