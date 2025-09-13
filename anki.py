import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, ConversationHandler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

ADD_WORD, ADD_DEFINITION = range(2)

vocab_cards = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in vocab_cards:
        vocab_cards[user_id] = []
    await update.message.reply_text(f'سلام {update.effective_user.first_name}. به لایتنر خوش اومدی. برای اضافه‌کردن کارت جدید /add را بزن.')


async def add_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("لطفا کلمه‌ای که می‌خوای یاد بگیری را وارد کن.")
    return ADD_WORD

async def add_word(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['word'] = update.message.text
    await update.message.reply_text(f'متوجه شدم. حالا معنای {context.user_data["word"]} را بنویس.')
    return ADD_DEFINITION

async def add_definition(update: Update, context: ContextTypes.DEFAULT_TYPE):
    definition = update.message.text
    word = context.user_data.pop('word')

    user_id = update.effective_user.id

    new_card = {'word': word, 'definition': definition, 'box': 1}
    vocab_cards[user_id].append(new_card)

    await update.message.reply_text(f'بسیار عالی! کارت {word} اضافه شد. این کارت در باکس اول است. کارت‌های بعدی را با /add اضافه کن یا با /list فهرست کارت‌ها را ببین.')

    return ConversationHandler.END

async def list_cards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in vocab_cards or not vocab_cards in vocab_cards[user_id]:
        await update.message.reply_text('شما هنوز فلش‌کارتی ندارید. با /add اولین کارت را بسازید.')
        return
    
    message = "کارت‌های شما: \n\n"
    for i, card in enumerate(vocab_cards[user_id]):
        message += f"**{card['word']}**\nDefinintion: {card['definition']}\nBox: {card['box']}\n\n"

    await update.message.reply_text(message)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("عملیات لغو شد.")
    return ConversationHandler.END

def main():
    token = "8390598827:AAHQGlobGR898ucjX0zgrR4KE6eXKm9RlT0"
    app = ApplicationBuilder().token(token).concurrent_updates(True).build()

    add_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states = {
            ADD_WORD: [MessageHandler(filters.TEXT & (~filters.COMMAND), add_word)],
            ADD_DEFINITION: [MessageHandler(filters.TEXT & (~filters.COMMAND), add_definition)],
        },
        fallbacks = [CommandHandler('cancel', cancel)]
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_cards))
    app.add_handler(add_handler)

    print("Bot is running...")

    app.run_polling()

if __name__ == "__main__":
    main()
