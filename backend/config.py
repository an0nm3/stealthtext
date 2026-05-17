import os
from dotenv import load_dotenv

load_dotenv()

HF_API_TOKEN = os.getenv("HF_API_TOKEN", "")
HUMANIZER_MODEL = os.getenv("HUMANIZER_MODEL", "meta-llama/Llama-3.1-8B-Instruct")
