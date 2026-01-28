import os, asyncio, yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler

TOKEN = "8473016314:AAFUf6LydsMnzRwHJnhafHnQp7vWZyknNMY"

def progress_hook(d, message, loop):
    if d['status'] == 'downloading':
        p = d.get('_percent_str', '0%')
        speed = d.get('_speed_str', 'N/A')
        total = d.get('_total_bytes_str', d.get('_total_bytes_estimate_str', 'N/A'))
        text = f"⏳ جاري التحميل... \nالنسبة: {p}\nالحجم: {total}\nالسرعة: {speed}"
        loop.create_task(message.edit_text(text))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🚀 البوت جاهز! ابعت الرابط وهحملهولك فوراً.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    if "http" not in url: return
    context.user_data['url'] = url
    keyboard = [
        [InlineKeyboardButton("🎥 فيديو جودة عالية", callback_data='best')],
        [InlineKeyboardButton("🎵 تحويل لصوت MP3", callback_data='mp3')]
    ]
    await update.message.reply_text('اختار النوع:', reply_markup=InlineKeyboardMarkup(keyboard))

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    url = context.user_data.get('url')
    choice = query.data
    status_msg = await query.edit_message_text("⏳ جاري تخطي الحماية والبدء...")
    loop = asyncio.get_event_loop()

    ydl_opts = {
        'outtmpl': 'downloads/%(title)s.%(ext)s',
        'progress_hooks': [lambda d: progress_hook(d, status_msg, loop)],
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'quiet': True,
        'no_warnings': True
    }

    if choice == 'mp3':
        ydl_opts.update({'format': 'bestaudio/best', 'postprocessors': [{'key': 'FFmpegExtractAudio','preferredcodec': 'mp3'}]})
    else:
        ydl_opts.update({'format': 'best'})

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            path = ydl.prepare_filename(info)
            if choice == 'mp3': path = path.rsplit('.', 1)[0] + '.mp3'
        
        await status_msg.edit_text("✅ تم بنجاح! جاري إرسال الملف...")
        await query.message.reply_document(document=open(path, 'rb'))
        os.remove(path)
    except Exception as e:
        await status_msg.edit_text(f"❌ خطأ: {str(e)}")

if __name__ == '__main__':
    if not os.path.exists('downloads'): os.makedirs('downloads')
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    app.add_handler(CallbackQueryHandler(button_click))
    app.run_polling()

