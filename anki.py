import logging
import random
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters, ConversationHandler

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

ADD_WORD, ADD_DEFINITION = range(2)
QUIZ_ANSWER = 2

vocab_cards = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in vocab_cards:
        vocab_cards[user_id] = []
    await update.message.reply_text(f'سلام {update.effective_user.first_name}. به لایتنر خوش اومدی. برای اضافه‌کردن کارت جدید /add را بزن. برای آزمون هم کافیه /quiz را بزنی.')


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

    new_card = {'word': word.strip().lower(), 'definition': definition, 'box': 1}
    vocab_cards[user_id].append(new_card)

    await update.message.reply_text(f'بسیار عالی! کارت {word} اضافه شد. این کارت در باکس اول است. کارت‌های بعدی را با /add اضافه کن یا با /list فهرست کارت‌ها را ببین.')

    return ConversationHandler.END

async def quiz_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in vocab_cards or not vocab_cards:
        await update.message.reply_text("هنوز فلش‌کارتی ثبت نکردی! برای ثبت اولین کارت /add را بزن.")
        return ConversationHandler.END
    
    card_to_quiz = get_card_to_quiz(user_id)
    if not card_to_quiz:
        await update.message.reply_text("به همه کلمات مسلط به نظر می رسی! برای اضافه‌کردن کارت جدید /add را بزن.")
        return ConversationHandler.END
    

    context.user_data['current_quiz_card'] = card_to_quiz

    await update.message.reply_text(f'این تعریف مربوط به کدام کلمه است؟ \n\n{card_to_quiz["definition"]}')

    return QUIZ_ANSWER

def get_card_to_quiz(user_id):
    user_cards = vocab_cards[user_id]
    random.shuffle(user_cards)
    return user_cards[0] if user_cards else None

async def check_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    current_card = context.user_data.pop('current_quiz_card')
    user_answer = update.message.text.strip().lower()

    if user_answer == current_card['word']:
        new_box = current_card['box'] + 1

        for i, card in enumerate(vocab_cards[user_id]):
            if card['word'] == current_card['word']:
                vocab_cards[user_id][i]['box'] = new_box
                break
        await update.message.reply_text(f'آفرین. یه چیزایی بلدی. درست بود. کارتت را بردم به خانه {new_box}.')
    else:
        current_card['box'] = 1

        for i, card in enumerate(vocab_cards[user_id]):
            if card['word'] == current_card['word']:
                vocab_cards[user_id][i]['box'] = 1
                break
        
        await update.message.reply_text(f'متاسفم جوابت اشتباه بود. جواب درست {current_card['word']} بود. برگردوندمش به خانه اول برای مرور بیشتر.')

    
    await update.message.reply_text('برای تست جدید /quiz را بزن. اگه می‌خوای لیست کارت‌ها را ببینی هم /list را بزن.')

    return ConversationHandler.END

async def list_cards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in vocab_cards or not vocab_cards[user_id]:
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
    token = "YOUR_API_TOKEN"
    app = ApplicationBuilder().token(token).concurrent_updates(True).build()

    add_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add_start)],
        states = {
            ADD_WORD: [MessageHandler(filters.TEXT & (~filters.COMMAND), add_word)],
            ADD_DEFINITION: [MessageHandler(filters.TEXT & (~filters.COMMAND), add_definition)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )

    quiz_handler = ConversationHandler(
        entry_points=[CommandHandler('quiz', quiz_start)],
        states={
            QUIZ_ANSWER: [MessageHandler(filters.TEXT & (~filters.COMMAND), check_answer)],
        },
        fallbacks=[CommandHandler('cancel', cancel)] 
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_cards))
    app.add_handler(add_handler)
    app.add_handler(quiz_handler)

    print("Bot is running...")

    app.run_polling()

if __name__ == "__main__":
    main()
