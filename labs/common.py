import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def chat():
    from langchain_openai import ChatOpenAI
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise RuntimeError("请先设置 DEEPSEEK_API_KEY")
    return ChatOpenAI(
        model=os.getenv("DEEPSEEK_MODEL") or "deepseek-chat",
        base_url=os.getenv("DEEPSEEK_BASE_URL") or "https://api.deepseek.com",
        api_key=os.environ["DEEPSEEK_API_KEY"], timeout=30, max_retries=1,
    )
