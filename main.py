
# -*- coding: utf-8 -*-

import os
import logging
import asyncio
import io
import PIL.Image
import google.generativeai as genai
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# 启用日志
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# 配置 Gemini
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
vision_model = genai.GenerativeModel('gemini-pro-vision')
image_model = genai.GenerativeModel('gemini-pro')

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="我是一个由 Gemini 驱动的机器人。跟我聊天吧！我还能理解图片，并为您画画。使用 /draw <提示>。")

async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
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


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if 'image' in context.user_data:
        image = context.user_data.pop('image')
        response = await asyncio.to_thread(vision_model.generate_content, [text, image])
    else:
        # 对纯文本消息使用纯文本模型
        response = await asyncio.to_thread(image_model.generate_content, text)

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

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """记录错误并发送电报消息通知开发人员。"""
    logging.error("处理更新时出现异常:", exc_info=context.error)

if __name__ == '__main__':
    application = ApplicationBuilder().token(os.getenv("TELEGRAM_BOT_TOKEN")).build()
    
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('draw', draw))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    # ...以及错误处理器
    application.add_error_handler(error_handler)
    
    application.run_polling()
