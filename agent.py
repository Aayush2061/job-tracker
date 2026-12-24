from google import genai
from google.genai import types

from config import settings

from agent_tools import count_applications, list_applications,update_status,create_application

from sqlalchemy import select
from sqlalchemy.orm import Session

from fastapi import HTTPException
from google.genai import errors

from models import ChatMessage

import logging

from fastapi import HTTPException
from google.genai import errors

logger = logging.getLogger("uvicorn.error")

count_declaration = {
    "name": "count_applications",
    "description": "Counts the user's job applications that have a given status.",
    "parameters": {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["applied", "interview", "offer", "rejected"],
                "description": "Only count applications with this status. Leave out to count all.",
            },
        },
    },
}

list_declaration = {
    "name": "list_applications",
    "description": "Lists the user's job applications (id, company, role, status). Optionally filter by status.",
    "parameters": {
        "type": "object",
        "properties": {
            "status": {
                "type": "string",
                "enum": ["applied", "interview", "offer", "rejected"],
                "description": "Only list applications with this status. Leave out to list all.",
            },
        },
    },
}

update_declaration = {
    "name": "update_status",
    "description": "Changes the status of one job application. Needs the application's id, so list applications first if you don't know it.",
    "parameters": {
        "type": "object",
        "properties": {
            "application_id": {"type": "integer", "description": "The id of the application to change."},
            "status": {
                "type": "string",
                "enum": ["applied", "interview", "offer", "rejected"],
                "description": "The new status.",
            },
        },
        "required": ["application_id", "status"],
    },
}

create_declaration = {
    "name": "create_application",
    "description": "Adds a new job application for the user. Needs the company and role. Status defaults to applied.",
    "parameters": {
        "type": "object",
        "properties": {
            "company": {"type": "string", "description": "The company name."},
            "role": {"type": "string", "description": "The job title."},
            "status": {
                "type": "string",
                "enum": ["applied", "interview", "offer", "rejected"],
                "description": "Initial status. Leave out for applied.",
            },
        },
        "required": ["company", "role"],
    },
}

client = genai.Client(api_key=settings.gemini_api_key)
config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[count_declaration, list_declaration,update_declaration,create_declaration])]
)

def run_agent(db: Session, user_id: int, question: str) -> str:
    history = db.scalars(
        select(ChatMessage)
        .where(ChatMessage.user_id == user_id)
        .order_by(ChatMessage.id.desc())
        .limit(10)
    ).all()
    history.reverse()

    contents = [
        types.Content(role=m.role, parts=[types.Part(text=m.content)])
        for m in history
    ]

    contents.append(types.Content(role="user", parts=[types.Part(text=question)]))

    for round_number in range(5):
        try:
            response = client.models.generate_content(
                model=settings.gemini_model, contents=contents, config=config
            )
        except errors.ServerError as e:
            logger.error("Gemini server error: %s", e)
            raise HTTPException(status_code=503, detail="AI service is busy, try again in a minute")
        except errors.ClientError:
            logger.error("Gemini client error: %s", e)
            if "location is not supported" in str(e):
                raise HTTPException(
                    status_code=503,
                    detail="AI is not available from this server's region",
                )
            raise HTTPException(status_code=502, detail="AI service rejected the request")
            
        part = response.candidates[0].content.parts[0]

        if not part.function_call:
            answer = response.text
            db.add(ChatMessage(user_id=user_id, role="user", content=question))
            db.add(ChatMessage(user_id=user_id, role="model", content=answer))
            db.commit()
            return response.text

        
        call = part.function_call
        # print("Round", round_number + 1, "- model asked for:", call.name, dict(call.args))

        if call.name == "count_applications":
            result = count_applications(db, user_id, call.args.get("status"))
        elif call.name == "list_applications":
            result = list_applications(db, user_id , call.args.get("status"))
        elif call.name == "update_status":
            result = update_status(db, user_id, call.args.get("application_id"), call.args.get("status", ""))
        elif call.name == "create_application":
            result = create_application(db, user_id, call.args.get("company", ""), call.args.get("role", ""), call.args.get("status", "applied"))
        else:
            result = {"error": "Unknown tool"}

        # return result
        contents.append(response.candidates[0].content)
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                name=call.name, response=result
            )],
            )
        )
    return "Stopped: the agent hit the round limit without finishing."
    