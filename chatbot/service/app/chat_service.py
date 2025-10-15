from datetime import datetime
from typing import List

from langchain_deepseek import ChatDeepSeek
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

from .models import Message, RoleType, ChatResponse
from .config import config
import chatbot.service.app.db as db


llm = ChatDeepSeek(temperature=1.3, api_key=config.DEEPSEEK_API_KEY, model=config.DEEPSEEK_MODEL_NAME, max_tokens=config.DEEPSEEK_MAX_TOKENS)

chat_prompt_template = ChatPromptTemplate.from_messages([
    ("system", "你是一个智能聊天助手，请回答下面用户的问题。"),
    MessagesPlaceholder(variable_name="history"),
    ("human", "{question}")
])

class ChatService:
    def __init__(self):
        return

    @staticmethod
    async def chat(user_id, message) -> ChatResponse:
        chat_history = []
        chat_record = [{
            "user_id": user_id,
            "role": RoleType.human,
            "content": message,
            "timestamp": datetime.now()
        }]
        history = db.get_history_reverse(filters={"user_id": user_id},
                                 fields={"user_id":1, "role":1, "content":1, "_id": 0},
                                 limit=5)
        if history is not None:
            #history_doc = [Message(**utils.convert_object_id(doc)) for doc in history]
            history_doc = [Message(role=d["role"], content=d["content"]) for d in history]
            for h in history_doc:
                if h.role == RoleType.human:
                    chat_history.append(HumanMessage(content=h.content))
                elif h.role == RoleType.assistant:
                    chat_history.append(AIMessage(content=h.content))

        print("chat_history")
        print(chat_history)
        chain = chat_prompt_template | llm
        result = await chain.ainvoke({"history": chat_history, "question": message})

        if result is None or result.content.strip() == "":
            raise "**模型遇到错误，请稍后再试！**"

        chat_record.append({
            "user_id": user_id,
            "role": RoleType.assistant,
            "content": result.content.strip(),
            "timestamp": datetime.now()
        })

        db.save_chats(chat_record)

        return ChatResponse(user_id=user_id, role=RoleType.assistant, content=result.content.strip())

    @staticmethod
    def get_history(user_id) -> List[ChatResponse]:
        history_doc = db.get_history(filters={"user_id": user_id},
                                     fields={"user_id": 1, "role": 1, "content": 1, "_id": 0},
                                     limit=50)
        history_list = [ChatResponse(user_id=user_id, role=d["role"], content=d["content"]) for d in history_doc]

        return history_list




