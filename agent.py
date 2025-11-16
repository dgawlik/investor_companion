from google.adk.agents.llm_agent import Agent
from google.adk.models.llm_response import LlmResponse
from google.adk.tools import google_search, FunctionTool, agent_tool, load_memory
from google import genai
from google.genai import types
from google.adk.agents.callback_context import CallbackContext
from google.adk.models.google_llm import Gemini
from typing import Optional


from .yahoo_finance_mcp import yahoo_finance_tool
from .file_tool import read_file_tool, write_file_tool
from .dates import today_date
from .memory import  add_last_event_to_memory, search_memory

retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504], # Retry on these HTTP errors
)

async def simple_after_model_modifier(
    callback_context: CallbackContext, llm_response: LlmResponse
) -> Optional[LlmResponse]:
   await add_last_event_to_memory(llm_response)
   return llm_response



Agent_Search = Agent(
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    name='SearchAgent',
    instruction="""
    You're a spealist in Google Search
    """,
    tools=[google_search]
)

Agent_Librarian = Agent(
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    name='LibrarianAgent',
    instruction="""
    You're a specialist in taking notes and maintaining a library of economic knowledge.
    Write to file '.\economy.md' your notes. Prefer appending to overwriting, however you can overwrite if 
    you plan to generalize or rephrase existing rules. The notes should be in the format of economic rules 
    in form: GIVEN <condition> \n WHEN <trigger> \n THEN <outcome> \n separated by \n ---- \n.

    """,
    tools=[
        FunctionTool(
            func=read_file_tool,
        ),
        FunctionTool(
            func=write_file_tool,
        ),
        FunctionTool(func=search_memory)
    ],
)


root_agent = Agent(
    model='gemini-2.5-flash',
    name='root_agent',
    description='''Financial expert agent that helps users infer investing decisions
    ''',
    instruction='''You are financial expert agent that helps users infer investing decisions 
    and general economic understanding. You are equpped with long term memory via search_memory tool, 
    whenever user asks you to reach for long term memory you will formulate query that when summarized will have 
    same embedding as the event in the memory.

    You are equipped with yahoo_finance_tool which allows you to get market price for a date or range however don't use 
    get news tool of this toolbox, for that use Agent_Search. Agent_Search allows you use google search 
    for the things you need to ground your market research in up-to-date information. When you don't know 
    something about the market or economy use Agent_Search to find the information you need.

    Use Agent_Librarian to maintain high quality notes about economic rules governing price movements. When user asks 
    you to generalize economic rules from conversation pass them to Agent_Librarian to write.
    ''',
    tools=[yahoo_finance_tool, 
           agent_tool.AgentTool(agent=Agent_Search), 
           agent_tool.AgentTool(agent=Agent_Librarian),
             FunctionTool(func=today_date),
             FunctionTool(func=search_memory)],
    after_model_callback=simple_after_model_modifier,
)


