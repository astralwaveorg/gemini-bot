# -*- coding: utf-8 -*-

import asyncio
import io
import logging
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters
from bot.gemini import get_model

image_model = get_model()

async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = context.matches[0].group(1)
    if not prompt:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="请提供绘画提示。用法：/draw <提示>")
        return

    # 请求 Gemini 生成 SVG
    response = await asyncio.to_thread(image_model.generate_content, f"生成一个关于 {prompt} 的简单SVG。SVG代码应包含在 ```svg ... ``` 中。")
    
    # 从响应中提取 svg 代码
    try:
        svg_code = response.text.split("```svg")[1].split("```")[0]
        svg_file = io.BytesIO(svg_code.encode())
        await context.bot.send_document(chat_id=update.effective_chat.id, document=svg_file, filename="drawing.svg")
    except (IndexError, AttributeError):
        await context.bot.send_message(chat_id=update.effective_chat.id, text=f"对不起，我画不出来。我从API得到的响应无效。这是我收到的响应: {response.text}")
    except Exception as e:
        logging.error(f"生成图像时出错: {e}")
        await context.bot.send_message(chat_id=update.effective_chat.id, text="绘制图像时发生意外错误。")

draw_handler = MessageHandler(filters.Regex('^🎨 绘画 (.+)$'), draw)
