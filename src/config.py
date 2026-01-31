import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')  # Опционально

    # Local settings
    VECTOR_DB_PATH = "./data/knowledge_base"
    DATA_BASE_URL = os.getenv('DATA_BASE_URL')


config = Config()