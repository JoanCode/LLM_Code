import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# OpenAI 配置
#OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
#OPENAI_MODEL_NAME = os.getenv("OPENAI_MODEL_NAME", "gpt-4o-mini")

# DeepSeek 配置
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_MODEL_NAME = os.getenv("DEEPSEEK_MODEL_NAME")

# MongoDB 配置
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "LLM")
MONGODB_COLLECTION = os.getenv("MONGODB_COLLECTION", "translation")
MONGODB_MAX_POOL_SIZE = os.getenv("MONGODB_MAX_POOL_SIZE", 10)

# 应用配置
APP_NAME = os.getenv("APP_NAME", "Language Translation Service")
APP_VERSION = os.getenv("APP_VERSION", "0.0.1")
APP_DESCRIPTION = "A translation API using FastAPI, LangChain, OpenAI and MongoDB"

