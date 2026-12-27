from aiogram.types import Message


def split_message(text: str, limit: int = 4000) -> list[str]:
    text = text or ""
    chunks = []
    while len(text) > limit:
        cut = text.rfind("\n", 0, limit)
        if cut < limit // 2:
            cut = limit
        chunks.append(text[:cut])
        text = text[cut:].lstrip()
    if text:
        chunks.append(text)
    return chunks


async def send_long_message(message: Message, text: str):
    for part in split_message(text):
        await message.answer(part)
