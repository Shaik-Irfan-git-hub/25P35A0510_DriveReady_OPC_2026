
import os
from dotenv import load_dotenv
from google import genai

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# Load environment variables
load_dotenv()

# API keys
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
    raise ValueError("API keys are missing from .env!")

# Initialize Gemini
gemini_client = genai.Client(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# Start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "Hello! 👋 Welcome to DermoGPT.\n\n"
        "I'm your AI skin-care information assistant.\n"
        "Ask me anything about skin, hair, and nails!"
    )


# Handle user messages using Gemini
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_message = update.message.text

    # Show typing indicator
    await update.message.chat.send_action("typing")

    try:
        prompt = f"""
        You are DermoGPT, an AI dermatology education assistant.

        Answer the user's question clearly and in simple language.

        Important rules:
        - Provide general skin-care and dermatology education.
        - Do not claim to diagnose medical conditions.
        - Do not prescribe medicines or dosages.
        - Recommend consulting a qualified dermatologist
          for persistent or concerning symptoms.
        - For urgent symptoms, recommend prompt medical care.

        User question: {user_message}
        """

        response = await gemini_client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        answer = response.text

        if not answer:
            answer = "Sorry, I couldn't generate a response. Please try again."

        # Telegram message limit is 4096 characters
        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i + 4000])

    except Exception as e:
        print("Gemini Error:", e)

        await update.message.reply_text(
            "Sorry! I'm having trouble generating an answer. "
            "Please try again later."
        )


# Main function
def main():

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("DermoGPT AI is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
