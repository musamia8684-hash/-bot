import logging
from openai import AsyncOpenAI
from config import settings

log = logging.getLogger(__name__)

client = AsyncOpenAI(
    api_key=settings.ARENA_API_KEY,
    base_url=settings.ARENA_BASE_URL.rstrip("/"),
    timeout=60.0,
    max_retries=2,
)

SYSTEM_PROMPT = (
    "You are JISAN AI, a helpful, friendly and accurate assistant. "
    "Reply in the language used by the user. Prefer clear Bengali when the "
    "user writes in Bengali. Be honest when uncertain, and do not invent facts."
)


async def generate_reply(history: list[dict]) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]
    response = await client.chat.completions.create(
        model=settings.ARENA_MODEL,
        messages=messages,
        max_tokens=settings.MAX_REPLY_TOKENS,
        temperature=0.7,
    )
    answer = response.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("The AI provider returned an empty response")
    return answer.strip()
