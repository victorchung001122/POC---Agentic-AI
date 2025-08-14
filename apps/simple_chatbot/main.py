import os
import sys
import json
import httpx
import gradio as gr
from typing import List, Tuple

# Add project root to path to allow importing from src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src import config

import asyncio
from langchain_core.messages import HumanMessage
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import AgentType, initialize_agent
from langchain_community.utilities import GoogleTrendsAPIWrapper, GoogleFinanceAPIWrapper
from langchain_community.tools.google_trends import GoogleTrendsQueryRun
from langchain_community.tools.google_finance import GoogleFinanceQueryRun
from langchain_google_community import GoogleSearchAPIWrapper
from langchain_core.tools import tool


# Set environment variables for LangChain tools that expect them
os.environ["GOOGLE_API_KEY"] = config.GOOGLE_API_KEY
os.environ["GOOGLE_CSE_ID"] = config.GOOGLE_CSE_ID
os.environ["SERPAPI_API_KEY"] = config.SERPAPI_API_KEY
os.environ["OPENWEATHERMAP_API_KEY"] = config.OPENWEATHERMAP_API_KEY
os.environ["USER_AGENT"] = "testing" # This can also be moved to config if needed

# --- Global variables for Agent and MCP Client ---
agent_chain = None
mcp_client = None

@tool
def google_search(input: str) -> str:
    """do google search based on the input and return the details of top 3 result"""
    search_result = GoogleSearchAPIWrapper(k=3).run(input)
    return search_result

@tool
def google_search_top3_metadata(input: str) -> str:
    """do google search based on the input and return the metadata of top 3 result, including title, link, snippet"""
    search_result = GoogleSearchAPIWrapper().results(input, 3)
    return search_result

async def initialize_agent_async():
    global agent_chain, mcp_client

    if agent_chain is not None:
        return

    # Initialize MCP Client
    mcp_client = await MultiServerMCPClient(
        {
            "internal_knowledge_base": {
                "command": "python",
                "args": ["servers/knowledge_base/main.py"],
                "transport": "stdio",
            }
        }
    ).__aenter__()

    # Initialize LangChain Chat Model
    llm = init_chat_model(
        "deepseek-chat",
        model_provider="deepseek",
        http_client=httpx.Client(verify=False),
        temperature=1,
        max_tokens=500,
        timeout=None,
        max_retries=2,
        api_key=config.DEEPSEEK_API_KEY,
    )

    # Load tools into agent
    tools = mcp_client.get_tools() # Get tools from the knowledge base server

    # Add other tools
    tools.extend([
        GoogleTrendsQueryRun(api_wrapper=GoogleTrendsAPIWrapper()),
        GoogleFinanceQueryRun(api_wrapper=GoogleFinanceAPIWrapper()),
        google_search,
        google_search_top3_metadata
    ])

    agent_chain = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        handle_parsing_errors="Check your output and ensure it conforms!"
    )

async def get_ai_response(user_message):
    if not user_message.strip():
        return "Please provide a specific question."

    await initialize_agent_async()

    # The agent runs synchronously, so we run it in a separate thread
    # to avoid blocking the asyncio event loop.
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,
        agent_chain.invoke,
        [HumanMessage(content=user_message)]
    )
    return result['output']


def user(user_message, history: list):
    return user_message, history + [{"role": "user", "content": user_message}]

async def bot(user_message, history: list):
    bot_message = await get_ai_response(user_message)
    history.append({"role": "assistant", "content": ""})
    for character in bot_message:
        history[-1]['content'] += character
        yield history

def clear_history():
    return []

# Setup Gradio interface
with gr.Blocks() as demo:
    chatbot = gr.Chatbot(type="messages")
    msg = gr.Textbox()
    clear = gr.Button("Clear")

    msg.submit(user, inputs=[msg, chatbot], outputs=[msg, chatbot], queue=False).then(
        bot, inputs=[msg, chatbot], outputs=chatbot
    )
    clear.click(clear_history, [], chatbot)

if __name__ == "__main__":
    demo.launch(debug=True)