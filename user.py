import logging
import time
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from database.db import upsert_user, add_message, get_history, clear_history
from keyboards.inline import main_keyboard
from services.arena import generate_reply
from services.telegram import send_long_message
from config import settings

router = Router(name="user")
log = logging.getLogger(__name__)
_last_request: dict[int, float] = {}


@router.message(CommandStart())
async def start(message: Message):
    user = message.from_user
    await upsert_user(user.id, user.username, user.first_name)
    await message.answer(
        f"হ্যালো {user.first_name or 'বন্ধু'}! 👋\n\n"
        "<b>JISAN AI</b>-তে স্বাগতম। আমি তোমার AI assistant।\n"
        "যেকোনো প্রশ্ন লিখে পাঠাও। নতুন কথোপকথন শুরু করতে /reset লিখো।",
        reply_markup=main_keyboard(),
    )


@router.message(Command("help"))
@router.message(F.text == "ℹ️ সাহায্য")
async def help_command(message: Message):
    await message.answer(
        "<b>JISAN AI — ব্যবহার নির্দেশিকা</b>\n\n"
        "• সাধারণ প্রশ্ন: মেসেজ লিখে পাঠাও\n"
        "• /start — বট শুরু\n"
        "• /reset — আগের কথোপকথন মুছবে\n"
        "• /help — সাহায্য\n\n"
        "তোমার কথোপকথনের সীমিত সাম্প্রতিক অংশ উত্তর তৈরির জন্য সংরক্ষিত থাকে।"
    )


@router.message(Command("reset"))
@router.message(F.text == "🆕 নতুন চ্যাট")
async def reset_command(message: Message):
    if message.from_user:
        await clear_history(message.from_user.id)
    await message.answer("নতুন চ্যাট শুরু হয়েছে। আগের কথোপকথনের Context মুছে দেওয়া হয়েছে।")


@router.message(F.text)
async def chat(message: Message):
    user = message.from_user
    if not user or not message.text:
        return

    await upsert_user(user.id, user.username, user.first_name)
    now = time.monotonic()
    previous = _last_request.get(user.id, 0)
    if now - previous < settings.USER_COOLDOWN_SECONDS:
        await message.answer("একটু অপেক্ষা করে আবার চেষ্টা করো।")
        return
    _last_request[user.id] = now

    prompt = message.text.strip()
    if not prompt:
        return

    status = await message.answer("⏳ ভাবছি...")
    try:
        await add_message(user.id, "user", prompt)
        history = await get_history(user.id, settings.MAX_HISTORY_MESSAGES)
        answer = await generate_reply(history)
        await add_message(user.id, "assistant", answer)
        await status.delete()
        await send_long_message(message, answer)
    except Exception:
        log.exception("AI request failed for user_id=%s", user.id)
        try:
            await status.edit_text(
                "দুঃখিত, এই মুহূর্তে উত্তর তৈরি করা যাচ্ছে না। "
                "কিছুক্ষণ পরে আবার চেষ্টা করো।"
            )
        except Exception:
            await message.answer("দুঃখিত, AI সার্ভিসে সমস্যা হয়েছে। পরে আবার চেষ্টা করো।")
