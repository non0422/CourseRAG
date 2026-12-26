import asyncio
import sys
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main():
    client = MultiServerMCPClient({"course": {
        "command": sys.executable, "args": ["-m", "labs.mcp_server"], "transport": "stdio"
    }})
    tools = await client.get_tools()
    by_name = {t.name: t for t in tools}
    print(sorted(by_name))
    print(await by_name["clock"].ainvoke({}))
    print(await by_name["draft"].ainvoke({"subject": "课堂实验", "body": "请核对资料目录。"}))


if __name__ == "__main__":
    asyncio.run(main())
