import os

from dotenv import load_dotenv
load_dotenv()

class Config(object):
    # DeepSeek 配置
    DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
    DEEPSEEK_MODEL_NAME = os.getenv("DEEPSEEK_MODEL_NAME")
    DEEPSEEK_MAX_TOKENS = os.getenv("DEEPSEEK_MAX_TOKENS")

    # MongoDB 配置
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "LLM")
    MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "chatbot")
    MONGODB_MAX_POOL_SIZE = os.getenv("MONGODB_MAX_POOL_SIZE", 10)

    # 应用配置
    APP_NAME = os.getenv("APP_NAME", "Chat Bot Service")
    APP_VERSION = os.getenv("APP_VERSION", "0.0.1")
    APP_DESCRIPTION = "A Chat Bot Service using FastAPI, LangChain, OpenAI and MongoDB"

config = Config()
