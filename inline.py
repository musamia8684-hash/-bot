from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🆕 নতুন চ্যাট"), KeyboardButton(text="ℹ️ সাহায্য")],
        ],
        resize_keyboard=True,
        input_field_placeholder="JISAN AI-কে কিছু জিজ্ঞেস করুন...",
    )
