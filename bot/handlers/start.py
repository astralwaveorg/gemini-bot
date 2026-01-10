# -*- coding: utf-8 -*-

from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler, MessageHandler, filters

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply_keyboard = [["🎨 绘画", "🎭 角色扮演"], ["🗑️ 清除会话", "❓ 帮助"]]
    await update.message.reply_text(
        "我是一个由 Gemini 驱动的机器人。跟我聊天吧！我还能理解图片，并为您画画。",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True),
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Displays info on how to use the bot."""
    await update.message.reply_text(
        """
        欢迎使用 Gemini 聊天机器人！
        
        功能:
        - **文字聊天**: 直接与我对话。
        - **图片理解**: 发送图片，然后可以就图片提问。
        - **文件处理**: 发送 .txt, .md, 或 .pdf 文件，我会为您总结内容。
        
        命令:
        - `🎨 绘画 <提示>`: 根据您的提示生成一张图片。
        - `🎭 角色扮演 <角色>`: 让我扮演一个角色。
        - `🗑️ 清除会话`: 清除当前的聊天记录。
        - `❓ 帮助`: 显示此帮助信息。
        
        您也可以使用下方的键盘按钮来快速访问这些功能。
        """
    )


start_handler = CommandHandler('start', start)
help_handler = CommandHandler('help', help_command)

# Handlers for keyboard buttons
draw_button_handler = MessageHandler(filters.Regex('^🎨 绘画$'), lambda update, context: update.message.reply_text("请在输入框输入 `🎨 绘画 <您的提示>`"))
roleplay_button_handler = MessageHandler(filters.Regex('^🎭 角色扮演$'), lambda update, context: update.message.reply_text("请在输入框输入 `🎭 角色扮演 <您想扮演的角色>`"))
clear_button_handler = MessageHandler(filters.Regex('^🗑️ 清除会话$'), lambda update, context: context.bot.send_message(chat_id=update.effective_chat.id, text="请在输入框输入 `🗑️ 清除会话`"))
help_button_handler = MessageHandler(filters.Regex('^❓ 帮助$'), help_command)
