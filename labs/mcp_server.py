from mcp.server.fastmcp import FastMCP
from labs.actions import clock, draft

server = FastMCP("course-lab")
server.tool()(clock)
server.tool()(draft)

if __name__ == "__main__":
    server.run(transport="stdio")
