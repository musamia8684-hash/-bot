import logging
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from config import settings
from database.db import stats, all_user_ids

router = Router(name="admin")
log = logging.getLogger(__name__)


def is_admin(message: Message) -> bool:
    return bool(message.from_user and message.from_user.id in settings.admin_ids)


@router.message(Command("stats"))
async def stats_command(message: Message):
    if not is_admin(message):
        return
    users, messages = await stats()
    await message.answer(
        f"<b>JISAN AI Admin Statistics</b>\n\n"
        f"👥 Total users: <code>{users}</code>\n"
        f"💬 Stored messages: <code>{messages}</code>"
    )


@router.message(Command("broadcast"))
async def broadcast_command(message: Message):
    if not is_admin(message):
        return
    text = (message.text or "").partition(" ")[2].strip()
    if not text:
        await message.answer("ব্যবহার: /broadcast তোমার ঘোষণা")
        return
    ids = await all_user_ids()
    sent = failed = 0
    for user_id in ids:
        try:
            await message.bot.send_message(user_id, text)
            sent += 1
        except Exception as exc:
            failed += 1
            log.info("Broadcast failed for %s: %s", user_id, exc)
    await message.answer(f"Broadcast শেষ। সফল: {sent}, ব্যর্থ: {failed}")
