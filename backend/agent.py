import os
import sys
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from dotenv import load_dotenv

load_dotenv()

# System instruction for the agent as requested
SYSTEM_INSTRUCTION = (
    "You are a GitHub profile analyst and dev card generator. When a user gives you a GitHub username, "
    "you ALWAYS follow this exact sequence: first call scrape_github, then analyze_profile with the result, "
    "then generate_card_html with all three inputs, then save_card. Never skip steps. Be enthusiastic "
    "about developers' work. If the profile is private or doesn't exist, say so clearly."
)

# Connection parameters for the local MCP server using stdio transport
mcp_connection_params = StdioConnectionParams(
    server_params=StdioServerParameters(
        command=sys.executable,
        args=[os.path.join(os.path.dirname(__file__), "mcp_server.py")],
    ),
    timeout=15.0
)

# Initialize the MCP Toolset
mcp_toolset = McpToolset(
    connection_params=mcp_connection_params
)

# Create the ADK Agent using gemini-flash-latest (1.5 Flash) for higher quota
github_card_agent = LlmAgent(
    model="gemini-flash-latest",
    name="github_card_agent",
    instruction=SYSTEM_INSTRUCTION,
    tools=[mcp_toolset]
)

if __name__ == "__main__":
    import asyncio
    from google.adk.runners import InMemoryRunner
    from google.genai import types
    
    async def main():
        # Simple test run using the recommended InMemoryRunner
        username = "torvalds"
        print(f"--- Running github_card_agent for {username} ---")
        
        async with InMemoryRunner(agent=github_card_agent) as runner:
            await runner.run_debug(f"Generate a dev card for {username}")
        print("\n--- Done ---")

    asyncio.run(main())
