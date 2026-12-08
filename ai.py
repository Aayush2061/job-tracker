# AI helpers: extract structured job info from text using Gemini.

from fastapi import HTTPException
from google import genai
from google.genai import errors, types

from config import settings
from schemas import JobInfo

import logging

logger = logging.getLogger("uvicorn.error")

PROMPT = (
    "Extract the job details from the posting below. "
    "If a field is not stated in the text, use null. Do not guess.\n\n"
)


def extract_job_info(text: str) -> JobInfo:
    client = genai.Client(api_key=settings.gemini_api_key)
    try:
        response = client.models.generate_content(
            model=settings.gemini_model,
            contents=PROMPT + text,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=JobInfo,
            ),
        )
    except errors.ServerError as e:
        logger.error("Gemini server error: %s", e)
        raise HTTPException(status_code=503, detail="AI service is busy, try again in a minute")
        
    except errors.ClientError as e:
        logger.error("Gemini client error: %s", e)
        if "location is not supported" in str(e):
            raise HTTPException(
                status_code=503,
                detail="AI is not available from this server's region",
            )
        raise HTTPException(status_code=502, detail="AI service rejected the request")
    if response.parsed is None:
        raise HTTPException(status_code=502, detail="AI returned an unreadable result")
    return response.parsed
    
