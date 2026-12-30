import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER = str(Path(__file__).with_name("server.py"))


async def main():
    params = StdioServerParameters(command=sys.executable, args=[SERVER])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])
            good = await session.call_tool("scenario", {"weight_pct": 40, "shock_pct": -10})
            print(good.content[0].text)
            bad = await session.call_tool("scenario", {"weight_pct": 140, "shock_pct": -10})
            print("140% rejected:", bad.isError)
            assert json.loads(good.content[0].text)["change_cad"] == -4000
            assert bad.isError
            print("All checks passed")


asyncio.run(main())
