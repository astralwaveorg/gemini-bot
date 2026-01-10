# -*- coding: utf-8 -*-

import io
import asyncio
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from bot.gemini import get_model
from pypdf import PdfReader

text_model = get_model('gemini-pro')

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file = await context.bot.get_file(update.message.document.file_id)
    file_name = update.message.document.file_name
    
    if file_name.endswith('.txt') or file_name.endswith('.md'):
        f = io.BytesIO()
        await file.download_to_memory(f)
        f.seek(0)
        content = f.read().decode('utf-8')
        prompt = f"请总结以下文件内容: 

{content}"
    elif file_name.endswith('.pdf'):
        f = io.BytesIO()
        await file.download_to_memory(f)
        f.seek(0)
        reader = PdfReader(f)
        content = ""
        for page in reader.pages:
            content += page.extract_text()
        prompt = f"请总结以下PDF文件内容: 

{content}"
    else:
        await update.message.reply_text("对不起，我只支持 .txt, .md, 和 .pdf 文件。")
        return

    response = await asyncio.to_thread(text_model.generate_content, prompt)
    await update.message.reply_text(response.text)

file_handler = MessageHandler(filters.Document.ALL, handle_file)
