import json
from datetime import date, datetime
from decimal import Decimal
from typing import List, Dict, Any

from app.llm.client import client, OPENAI_MODEL
from app.llm.prompts import RESPONSE_FORMATTING_PROMPT


def _json_default(obj: Any) -> Any:
    """Custom JSON serializer for types not supported by default json module."""
    if isinstance(obj, (datetime, date)):
        return obj.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(obj, Decimal):
        return float(obj)
    return str(obj)


def _build_markdown_table(records: List[Dict[str, Any]]) -> str:
    """
    Fallback: build a clean Markdown table from a list of dicts.
    Used when the LLM call fails to ensure the user always sees readable output.
    """
    if not records:
        return "No results found."

    headers = list(records[0].keys())
    col_widths = {h: max(len(str(h)), *(len(str(r.get(h, ""))) for r in records)) for h in headers}

    header_row = " | ".join(str(h).ljust(col_widths[h]) for h in headers)
    separator  = " | ".join("-" * col_widths[h] for h in headers)
    rows = [
        " | ".join(str(r.get(h, "")).ljust(col_widths[h]) for h in headers)
        for r in records
    ]

    return f"| {header_row} |\n| {separator} |\n" + "\n".join(f"| {row} |" for row in rows)


async def format_response(user_question: str, query_data: List[Dict[str, Any]]) -> str:
    """
    Call 2 of the pipeline: Asynchronously send the original question and the
    raw JSON list of rows back to Gemini to synthesize a clean, user-friendly
    markdown table or textual summary.

    Falls back to a built-in Markdown table if the LLM call fails, so the user
    never sees raw Python repr or datetime objects.
    """
    # If query_data is empty, bypass LLM to save latency and ensure accuracy
    if not query_data:
        return "No results found."

    # Serialize data cleanly — datetime, Decimal etc. become readable strings
    serialized_data = json.dumps(query_data, default=_json_default, indent=2)

    prompt = f"""Please format the following data in response to the user's question.

User Question: {user_question}

Database Records (JSON):
{serialized_data}
"""

    try:
        response = await client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": RESPONSE_FORMATTING_PROMPT},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,  # Keep temperature low for formatting fidelity
        )

        text = response.choices[0].message.content if response.choices[0].message.content else None
        if text:
            return text.strip()

        # LLM returned empty/blocked response — use built-in fallback
        print("Warning: Gemini returned empty response for formatting. Using built-in table.")
        return _build_markdown_table(query_data)

    except Exception as e:
        # Log the real error for debugging, but show clean output to the user
        print(f"Error during response formatting (Call 2): {type(e).__name__}: {e}")
        return _build_markdown_table(query_data)
