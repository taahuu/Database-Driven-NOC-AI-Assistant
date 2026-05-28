import json
from typing import Dict, Any
from app.llm.client import client, OPENAI_MODEL
from app.llm.prompts import INTENT_EXTRACTION_PROMPT

async def extract_intent(user_question: str) -> Dict[str, Any]:
    """
    Call 1 of the pipeline: Asynchronously send the user question to OpenAI
    with temperature=0.0 and response_format={"type": "json_object"} to parse
    the query into a structured intent and filter parameters.
    """
    try:
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": INTENT_EXTRACTION_PROMPT},
                {"role": "user", "content": user_question}
            ],
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        # Parse the JSON response
        text_content = response.choices[0].message.content or "{}"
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
