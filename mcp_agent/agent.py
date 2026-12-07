# from google.adk.agents.llm_agent import Agent

# root_agent = Agent(
#     model='gemini-3.5-flash',
#     name='root_agent',
#     description='A helpful assistant for user questions.',
#     instruction='Answer user questions to the best of your knowledge',
# )


import os
from pathlib import Path
# from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters


# load_dotenv()

# github_token = os.getenv("GITHUB_TOKEN")
# if not github_token:
#     raise ValueError("Add GITHUB_TOKEN to your .env file.")

folder = Path(__file__).parent.joinpath("files").resolve()
folder.mkdir(exist_ok=True)

filesystem_server_command = "cmd.exe" if os.name == "nt" else "npx"
filesystem_server_args = (
    ["/c", "npx", "-y", "@modelcontextprotocol/server-filesystem", str(folder)]
    if os.name == "nt"
    else ["-y", "@modelcontextprotocol/server-filesystem", str(folder)]
)

root_agent = Agent(
    name="filesystem_agent",
    model="gemini-3.5-flash",
    instruction=f"""You are a filesystem assistant for {folder}.
For file creation or edits, use the filesystem tools, including write_file.
Only access paths inside this directory, using absolute paths. Confirm a change
only after the tool succeeds. Ask for clarification if the requested file or
its contents are not clear.
""",
    tools=[
        # Read files from the local machine.
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params=StdioServerParameters(
                    command=filesystem_server_command,
                    args=filesystem_server_args,
                )
            )
        )

        # # Github MCP Server
        # McpToolset(
        #     connection_params=StreamableHTTPConnectionParams(
        #         url="https://api.githubcopilot.com/mcp/",
        #         headers={
        #             "Authorization": f"Bearer {github_token}",
        #         }
        #     )
        # )
    ]
)