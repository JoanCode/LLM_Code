from typing import List
#from langchain_openai import ChatOpe   nAI
from langchain_deepseek import ChatDeepSeek
from langchain.prompts import PromptTemplate
from translation_service.app.models import TranslationResponse, Language

#from translation_service.app.config import OPENAI_API_KEY, OPENAI_MODEL_NAME
from translation_service.app.config import DEEPSEEK_API_KEY, DEEPSEEK_MODEL_NAME
from translation_service.app.database import get_translations, save_translation
from datetime import datetime

#llm = ChatOpenAI(temperature=0, model=OPENAI_MODEL_NAME, api_key=OPENAI_API_KEY, max_tokens=200)
llm = ChatDeepSeek(temperature=0, api_key=DEEPSEEK_API_KEY, model=DEEPSEEK_MODEL_NAME)

# 创建语言检测提示模板
detection_prompt = PromptTemplate(
    input_variables=["text"],
    template="""
    请判断以下文本的主要语言。只需返回语言代码：例如 中文，英文，阿拉伯语，俄语，日语，韩语等等，不需要返回其他的解释或说明。
    
    文本：{text}
    
    语言类别：
    """)

# Prompt模板，明确指令
prompt_template = PromptTemplate(
    input_variables=["source_language", "target_language", "source_txt"],
    template="""
    你是一个专业的翻译助手。请将以下文本从{source_language}翻译成{target_language}。请确保翻译结果准确、自然，并符合目标语言的表达习惯。
    
    翻译要求：
    1. 保持原文的意思和语气、风格
    2. 翻译自然流畅，符合目标语言的表达习惯
    3. 如果是中文到英文的翻译，注意大小写和标点符号
    4. 保留专业术语和名称的表达形式
    5. 只返回翻译后的文本，不要添加任何额外的解释或内容

    原文：
    {source_txt}

    翻译：
    """)


def detect_language(text: str) -> str:
    """检测文本语言"""
    chain = detection_prompt | llm
    result = chain.invoke({"text": text})
    return result.content.strip()


async def translate(userid: int, source_language: str, target_language: str, source_txt: str) -> str:
    if source_language == target_language:
        return source_txt
    if source_language is None:
        source_language = detect_language(source_txt)
    else:
        source_language = Language.label(source_language.lower())

    target_language = Language.label(target_language.lower())

    chain = prompt_template | llm
    result = await chain.ainvoke({"source_language": source_language, "target_language": target_language, "source_txt": source_txt})

    if result is None or result.content.strip() == "":
        return "**模型遇到错误，请稍后再试！**"

    translate_record = {
        "user_id": userid,
        "source_language": source_language,
        "target_language": target_language,
        "source_txt": source_txt,
        "target_txt": result.content.strip(),
        "timestamp": datetime.now()
    }
    save_translation(translate_record)

    return translate_record["target_txt"]

def get_history(filters, limit: int) -> List[TranslationResponse]:
    results = get_translations(filters=filters, limit=limit)
    return results