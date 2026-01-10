# -*- coding: utf-8 -*-

import os
import google.generativeai as genai
from dotenv import load_dotenv

def configure_gemini():
    load_dotenv()
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

def get_model(model_name='gemini-pro'):
    return genai.GenerativeModel(model_name)

def start_chat(model):
    return model.start_chat(history=[])
