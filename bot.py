import os
import asyncio
import urllib3
import requests
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

TOKEN = "8874374202:AAEJVhDUjEooOVjEF8NOhM7QvEowILD6Qgg"
CHANNELS = ["@vs_c1", "@mmrtdaaa"]
RIGHTS = "\n\n حقوق المالك: @vs_c7"

async def check_subscriptions(user_id: int, context: ContextTypes.DEFAULT_TYPE):
    unsubscribed = []
    for ch in CHANNELS:
        try:
            m = await context.bot.get_chat_member(chat_id=ch, user_id=user_id)
            if m.status not in ['creator', 'administrator', 'member']:
                unsubscribed.append(ch)
        except Exception:
            pass
    return unsubscribed

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    unsub = await check_subscriptions(user_id, context)
    if unsub:
        msg = "⚠️ يجب عليك الاشتراك في القنوات التالية لاستخدام البوت:\n\n"
        for c in unsub: 
            msg += f"📢 {c}\n"
        await update.message.reply_text(msg)
        return
    await update.message.reply_text("أهلاً بك! أرسل رابط فيديو من (تيك توك أو إنستغرام) لتحميله فوراً." + RIGHTS)

async def download_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    url = update.message.text.strip()
    if not ("tiktok.com" in url or "instagram.com" in url):
        return

    user_id = update.effective_user.id
    unsub = await check_subscriptions(user_id, context)
    if unsub:
        msg = "⚠️ يجب عليك الاشتراك في القنوات التالية أولاً:\n\n"
        for c in unsub: 
            msg += f"📢 {c}\n"
        await update.message.reply_text(msg)
        return

    msg = await update.message.reply_text("⏳ جاري تحميل الفيديو...")

    file_path = f"video_{user_id}.mp4"
    if os.path.exists(file_path):
        os.remove(file_path)

    try:
        cmd = [
            "yt-dlp",
            "-f", "b/mp4/best",
            "-o", file_path,
            "--no-playlist",
            "--no-warnings",
            url
        ]

        process = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        await process.communicate()

        if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
            with open(file_path, "rb") as f:
                await update.message.reply_video(video=f, caption=f"📥 تم التحميل بنجاح!{RIGHTS}")
            os.remove(file_path)
            await msg.delete()
            return

        await msg.edit_text("عذراً، لم أتمكن من جلب هذا الرابط. تأكد أن الحساب عام وليس خاصاً.")

    except Exception as e:
        print(f"[خطأ]: {e}")
        if os.path.exists(file_path):
            os.remove(file_path)
        await msg.edit_text("حدث خطأ أثناء معالجة الرابط، أعد المحاولة لاحقاً.")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_media))
    
    print("🚀 البوت يعمل الآن...")
    app.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
