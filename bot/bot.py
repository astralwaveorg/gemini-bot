# -*- coding: utf-8 -*-

import os
import logging
from telegram.ext import ApplicationBuilder
from bot.gemini import configure_gemini
from bot.handlers.start import start_handler, help_handler, draw_button_handler, roleplay_button_handler, clear_button_handler, help_button_handler
from bot.handlers.draw import draw_handler
from bot.handlers.message import message_handler, photo_handler
from bot.handlers.roleplay import roleplay_handler, clear_handler
from bot.handlers.file import file_handler
from bot.handlers.errors import error_handler

# 启用日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

def create_bot():
    configure_gemini()
    application = ApplicationBuilder().token(os.getenv("TELEGRAM_BOT_TOKEN")).build()
    
    application.add_handler(start_handler)
    application.add_handler(help_handler)
    
    # Button handlers
    application.add_handler(draw_button_handler)
    application.add_handler(roleplay_button_handler)
    application.add_handler(clear_button_handler)
    application.add_handler(help_button_handler)
    
    # Command handlers
    application.add_handler(draw_handler)
    application.add_handler(roleplay_handler)
    application.add_handler(clear_handler)
    
    application.add_handler(message_handler)
    application.add_handler(photo_handler)
    application.add_handler(file_handler)
    
    application.add_error_handler(error_handler)
    
    return application

def run_bot():
    application = create_bot()
    application.run_polling()
