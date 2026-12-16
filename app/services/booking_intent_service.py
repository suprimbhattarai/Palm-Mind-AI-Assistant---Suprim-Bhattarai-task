import json
from datetime import datetime, timezone

from app.core.config import settings
from app.services.rag_service import get_gemini_client


def extract_booking_information(
    message: str,
    conversation_history: list[dict[str, str]],
    booking_draft: dict | None = None,
) -> dict:
    """
    Use Gemini to detect interview-booking intent and extract
    candidate information from the current message and conversation.
    """

    current_time = datetime.now(timezone.utc).isoformat()

    prompt = f"""
You are an interview scheduling assistant.

Your task is to identify whether the user wants to schedule
an interview and extract the available booking information.

Current UTC date and time: {current_time}

Existing booking draft:
{json.dumps(booking_draft or {}, ensure_ascii=False)}

Recent conversation history:
{json.dumps(conversation_history[-10:], ensure_ascii=False)}

Current user message:
{message}

Return ONLY a valid JSON object with exactly these fields:

{{
    "booking_intent": true,
    "candidate_name": null,
    "candidate_email": null,
    "interview_datetime": null
}}

Rules:
1. Set booking_intent to true if the user wants to schedule,
   arrange, or book an interview.
2. Otherwise, set booking_intent to false.
3. Extract the candidate's name and email when available.
4. Extract interview date and time as an ISO 8601 datetime string.
5. The datetime must include an explicit timezone offset.
6. Never guess a missing date, time, or timezone.
7. If the user gives a date and time without a timezone,
   return null for interview_datetime.
8. Use the existing draft and conversation history to understand
   information the user has already provided.
9. Do not treat unrelated information as booking details.
10. Use null for every missing or uncertain field.
11. Do not include Markdown or explanations outside the JSON.
"""

    client = get_gemini_client()

    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
    )

    response_text = response.text

    if not response_text:
        raise ValueError("Gemini returned an empty response.")

    cleaned_response = response_text.strip()

    if cleaned_response.startswith("```"):
        cleaned_response = cleaned_response.replace("```json", "", 1)
        cleaned_response = cleaned_response.replace("```", "").strip()

    try:
        extracted_data = json.loads(cleaned_response)
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Could not understand the booking information returned by Gemini."
        ) from exc

    if not isinstance(extracted_data, dict):
        raise ValueError("Gemini returned an invalid booking response.")

    return {
        "booking_intent": bool(extracted_data.get("booking_intent", False)),
        "candidate_name": extracted_data.get("candidate_name"),
        "candidate_email": extracted_data.get("candidate_email"),
        "interview_datetime": extracted_data.get("interview_datetime"),
    }
