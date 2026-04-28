"""
Telegram AI Clothes Changer Bot
Uses IDM-VTON (HuggingFace Space) for virtual try-on — FREE!
"""

import os
import io
import logging
import asyncio
import tempfile
import httpx
from pathlib import Path
from dotenv import load_dotenv

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    ConversationHandler,
    filters,
)
from gradio_client import Client, handle_file

load_dotenv()

# ─── Config ───────────────────────────────────────────────────────────────────
BOT_TOKEN   = os.getenv("BOT_TOKEN")
HF_SPACE    = os.getenv("HF_SPACE", "yisol/IDM-VTON")   # free HF Space

# ─── Conversation States ───────────────────────────────────────────────────────
WAITING_PERSON_PHOTO   = 1
WAITING_GARMENT_PHOTO  = 2
WAITING_DESCRIPTION    = 3

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ─── Helpers ──────────────────────────────────────────────────────────────────
async def download_telegram_photo(photo_file, suffix=".jpg") -> str:
    """Download a Telegram photo to a temp file and return its path."""
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    buf = await photo_file.download_as_bytearray()
    tmp.write(buf)
    tmp.flush()
    tmp.close()
    return tmp.name


def run_vton(person_path: str, garment_path: str, description: str) -> str:
    """
    Call the IDM-VTON HuggingFace Space.
    Returns the path to the output image.
    """
    client = Client(HF_SPACE)
    result = client.predict(
        dict={
            "background": handle_file(person_path),
            "layers":     [],
            "composite":  None,
        },
        garm_img=handle_file(garment_path),
        garment_des=description,
        is_checked=True,       # auto-masking on
        is_checked_crop=False,
        denoise_steps=30,
        seed=42,
        api_name="/tryon",
    )
    # result[0] is the output image path returned by the Space
    return result[0]


# ─── Handlers ─────────────────────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👕 *Welcome to AI Clothes Changer Bot!*\n\n"
        "Yeh bot tumhara outfit virtually change kar sakta hai using AI.\n\n"
        "How it works:\n"
        "1️⃣ Send your *full-body photo*\n"
        "2️⃣ Send the *garment/clothes photo* you want to try on\n"
        "3️⃣ AI will put those clothes on you! 🔥\n\n"
        "Send /tryon to start!",
        parse_mode="Markdown",
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *Commands:*\n"
        "/tryon — Start virtual try-on\n"
        "/cancel — Cancel current session\n"
        "/start — Welcome message\n\n"
        "💡 *Tips for best results:*\n"
        "• Use a clear, well-lit full-body photo\n"
        "• Garment photo should be on white background\n"
        "• Front-facing pose works best",
        parse_mode="Markdown",
    )


async def tryon_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "📸 *Step 1/3 — Your Photo*\n\n"
        "Apna ek *full-body photo* bhejo.\n"
        "Best results ke liye: front-facing, plain background.",
        parse_mode="Markdown",
    )
    return WAITING_PERSON_PHOTO


async def receive_person_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]   # highest resolution
    file  = await photo.get_file()
    path  = await download_telegram_photo(file)
    context.user_data["person_path"] = path

    await update.message.reply_text(
        "✅ Photo mil gayi!\n\n"
        "👔 *Step 2/3 — Garment Photo*\n\n"
        "Ab jo clothes pahanna chahte ho uski photo bhejo.\n"
        "White/plain background pe garment → best results!",
        parse_mode="Markdown",
    )
    return WAITING_GARMENT_PHOTO


async def receive_garment_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo = update.message.photo[-1]
    file  = await photo.get_file()
    path  = await download_telegram_photo(file)
    context.user_data["garment_path"] = path

    await update.message.reply_text(
        "✅ Garment photo mil gayi!\n\n"
        "📝 *Step 3/3 — Describe the garment*\n\n"
        "Briefly describe the garment (for better AI accuracy).\n"
        "Example: _\"blue denim jacket\"_ or _\"red floral dress\"_",
        parse_mode="Markdown",
    )
    return WAITING_DESCRIPTION


async def receive_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    description = update.message.text.strip()
    person_path  = context.user_data.get("person_path")
    garment_path = context.user_data.get("garment_path")

    if not person_path or not garment_path:
        await update.message.reply_text("⚠️ Photos missing. Please /tryon se dobara shuru karo.")
        return ConversationHandler.END

    processing_msg = await update.message.reply_text(
        "⏳ *AI processing your try-on...*\n\n"
        "Yeh 30–60 seconds le sakta hai. Please wait! 🙏",
        parse_mode="Markdown",
    )

    try:
        # Run in thread pool so it doesn't block the event loop
        loop = asyncio.get_event_loop()
        output_path = await loop.run_in_executor(
            None, run_vton, person_path, garment_path, description
        )

        with open(output_path, "rb") as f:
            await update.message.reply_photo(
                photo=f,
                caption="🎉 *Try-on complete!*\n\nAI ne tumhare outfit change kar diya.\nSend /tryon to try again!",
                parse_mode="Markdown",
            )

    except Exception as e:
        logger.error(f"VTON error: {e}")
        await update.message.reply_text(
            "❌ Kuch error aa gaya processing mein.\n\n"
            f"Error: `{str(e)[:200]}`\n\n"
            "Dobara try karo /tryon",
            parse_mode="Markdown",
        )

    finally:
        await processing_msg.delete()
        # Cleanup temp files
        for key in ("person_path", "garment_path"):
            p = context.user_data.get(key)
            if p and Path(p).exists():
                Path(p).unlink(missing_ok=True)
        context.user_data.clear()

    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "❌ Cancelled. Dobara shuru karne ke liye /tryon bhejo.",
    )
    return ConversationHandler.END


async def handle_unexpected_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Photo mili! Virtual try-on ke liye /tryon command use karo.",
    )


async def handle_unexpected_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Type /tryon to start clothes try-on, or /help for commands.",
    )


# ─── App ──────────────────────────────────────────────────────────────────────
def main():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN environment variable is not set!")

    app = Application.builder().token(BOT_TOKEN).build()

    # Conversation handler
    conv = ConversationHandler(
        entry_points=[CommandHandler("tryon", tryon_start)],
        states={
            WAITING_PERSON_PHOTO:  [MessageHandler(filters.PHOTO, receive_person_photo)],
            WAITING_GARMENT_PHOTO: [MessageHandler(filters.PHOTO, receive_garment_photo)],
            WAITING_DESCRIPTION:   [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_description)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_user=True,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help",  help_cmd))
    app.add_handler(conv)

    # Fallbacks outside conversation
    app.add_handler(MessageHandler(filters.PHOTO, handle_unexpected_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_unexpected_text))

    logger.info("🤖 Bot starting...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
