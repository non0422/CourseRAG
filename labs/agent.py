from langchain.agents import create_agent
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from labs.actions import clock, draft
from labs.common import chat


def run(saver):
    agent = create_agent(chat(), tools=[tool(clock), tool(draft)], checkpointer=saver,
                         system_prompt="时间必须查工具。仅拟稿，禁止声称已发送。")
    cases = [
        ("a", "查询当前北京时间，用它作为本次实验的开始时间。"),
        ("a", "用刚才的开始时间写一封实验通知草稿。"),
        ("b", "这段对话里我提供过实验开始时间吗？没有就回答没有。"),
    ]
    for thread, question in cases:
        state = agent.invoke({"messages": [{"role": "user", "content": question}]},
                             {"configurable": {"thread_id": thread}, "recursion_limit": 8})
        print(thread, state["messages"][-1].content)


if __name__ == "__main__":
    run(InMemorySaver())
