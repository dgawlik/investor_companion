from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

yahoo_finance_tool = MCPToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='uv',
                    args=[
                        "run",
                        "mcp-yahoo-finance",
                    ],
                ),
            )
        )