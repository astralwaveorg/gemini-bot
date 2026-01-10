# -*- coding: utf-8 -*-

import asyncio
import io
import PIL.Image
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from bot.gemini import get_model, start_chat

vision_model = get_model('gemini-pro-vision')
text_model = get_model('gemini-pro')

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if 'chat' not in context.user_data:
        context.user_data['chat'] = start_chat(text_model)
    
    chat = context.user_data['chat']
    text = update.message.text
    
    if 'image' in context.user_data:
        image = context.user_data.pop('image')
        response = await asyncio.to_thread(vision_model.generate_content, [text, image])
        await context.bot.send_message(chat_id=update.effective_chat.id, text=response.text)
    else:
        response = await asyncio.to_thread(chat.send_message, text)
        await context.bot.send_message(chat_id=update.effective_chat.id, text=response.text)


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await context.bot.get_file(update.message.photo[-1].file_id)
    f = await file.download_as_bytearray()
    
    image = PIL.Image.open(io.BytesIO(f))
    context.user_data['image'] = image
    
    if update.message.caption:
        response = await asyncio.to_thread(vision_model.generate_content, [update.message.caption, image])
        await context.bot.send_message(chat_id=update.effective_chat.id, text=response.text)
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="我已收到您的图片。您想了解什么？")

message_handler = MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
photo_handler = MessageHandler(filters.PHOTO, handle_photo)
