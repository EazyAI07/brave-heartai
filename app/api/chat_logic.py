# app/api/chat_logic.py
from app.api.chat import chat  # keep only data & logic, not route
import asyncio

# You should refactor chat.py so that the logic is in a function like this:
# def generate_chat_response(user_input, session_id)
# and the FastAPI route just calls that function.

from app.core.language import detect_language
from app.core.safety import detect_crisis, crisis_response
from app.core.prompts import system_prompt, user_prompt
from app.rag.retriever import retrieve_context
from app.core.config import CHAT_MODEL
from app.utils.logger import log_event
from app.core.memory import get_session, update_session
import openai

async def get_chat_response(user_input: str, session_id: str):
    log_event("Incoming chat request")

    if detect_crisis(user_input):
        log_event("Crisis detected")

    if not user_input or len(user_input.strip()) < 3:
        return "Please ask a complete question so I can try to help."

    language = detect_language(user_input)

    if detect_crisis(user_input):
        return crisis_response(language)

    context = retrieve_context(user_input)

    # Add session memory
    history = get_session(session_id)
    if history:
        history_text = "\n".join(f"User: {h['user']}\nBHat: {h['bot']}" for h in history)
        context = history_text + "\n\n" + context

    messages = [
        {"role": "system", "content": system_prompt(language)},
        {"role": "user", "content": user_prompt(context, user_input)}
    ]

    completion = openai.chat.completions.create(
        model=CHAT_MODEL,
        messages=messages,
        temperature=0.3
    )

    footer = (
        "\n\n—\n"
        "⚠️ I’m not a medical professional. "
        "If substance use is causing harm, consider seeking help "
        "from a qualified health provider."
    )

    final_response = completion.choices[0].message.content + footer

    # update memory
    update_session(session_id, user_input, final_response)

    return final_response
