# -*- coding: utf-8 -*-

from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from bot.gemini import get_model, start_chat

text_model = get_model('gemini-pro')

async def roleplay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    persona = context.matches[0].group(1)
    if not persona:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="请提供一个角色。用法：🎭 角色扮演 <角色>")
        return

    chat = start_chat(text_model)
    # Prepend the persona to the chat history
    chat.history.append({'role': 'user', 'parts': [f"从现在开始，你将扮演 {persona}。"]})
    chat.history.append({'role': 'model', 'parts': ["好的，我已经准备好了。"]})
    context.user_data['chat'] = chat
    
    await context.bot.send_message(chat_id=update.effective_chat.id, text=f"好的，我现在是 {persona}。")

async def clear(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if 'chat' in context.user_data:
        del context.user_data['chat']
    await context.bot.send_message(chat_id=update.effective_chat.id, text="聊天记录已清除。")

roleplay_handler = MessageHandler(filters.Regex('^🎭 角色扮演 (.+)
