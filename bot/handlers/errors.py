# -*- coding: utf-8 -*-

import logging
from telegram.ext import ContextTypes

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """记录错误并发送电报消息通知开发人员。"""
    logging.error("处理更新时出现异常:", exc_info=context.error)
