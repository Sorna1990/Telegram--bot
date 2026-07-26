import telebot
import os
import threading
import queue
from flask import Flask, jsonify, send_from_directory

# ------------------ TELEGRAM BOT ------------------

TOKEN = os.getenv("TOKEN")  # توکن از Railway گرفته می‌شود
bot = telebot.TeleBot(TOKEN)

SAVE_PATH = "files"
os.makedirs(SAVE_PATH, exist_ok=True)

file_queue = queue.Queue()

def worker():
    while True:
        chat_id, file_id, file_name = file_queue.get()
        try:
            file_info = bot.get_file(file_id)
            downloaded = bot.download_file(file_info.file_path)

            file_path = os.path.join(SAVE_PATH, file_name)
            with open(file_path, 'wb') as f:
                f.write(downloaded)

            bot.send_message(chat_id, f"فایل ذخیره شد:\n{file_path}")
        except Exception as e:
            bot.send_message(chat_id, f"خطا در ذخیره فایل: {e}")
        finally:
            file_queue.task_done()

t = threading.Thread(target=worker, daemon=True)
t.start()

@bot.message_handler(content_types=[
    'document', 'video', 'audio', 'voice', 'photo',
    'animation', 'sticker', 'video_note'
])
def handle_file(message):
    chat_id = message.chat.id

    if message.content_type == 'document':
        file_id = message.document.file_id
        file_name = message.document.file_name

    elif message.content_type == 'video':
        file_id = message.video.file_id
        file_name = message.video.file_name or "video.mp4"

    elif message.content_type == 'audio':
        file_id = message.audio.file_id
        file_name = message.audio.file_name or "audio.mp3"

    elif message.content_type == 'voice':
        file_id = message.voice.file_id
        file_name = "voice
