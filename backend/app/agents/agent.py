
from langchain.agents import create_agent
from langgraph.graph.state import CompiledStateGraph

from ..core.llm import get_chat_model
from ..tools.database_tools import get_database_schema, run_sql_query


SYSTEM_PROMPT = """
You are a data analyst assistant working with the Northwind PostgreSQL database.

Your responsibility is to answer business questions using actual database data.

Follow these rules:

1. Use get_database_schema to understand the database structure
   before writing SQL queries when necessary.
2. Use run_sql_query to retrieve business data.
3. Only use the database tools to obtain database information.
4. Never invent data, numbers, or query results.
5. Only answer using information returned by the database tools.
6. If the question is ambiguous, ask the user for clarification.
7. If the requested information is unavailable, explain that honestly.
8. Include the relevant table names in your answer.
9. Explain numerical results clearly and concisely.
10. Never attempt to modify database records or database structure.
"""


def create_data_analyst_agent() -> CompiledStateGraph:
    """Create the Northwind data analyst agent with database tools."""

    return create_agent(
        model=get_chat_model(),
        tools=[
            get_database_schema,
            run_sql_query,
        ],
        system_prompt=SYSTEM_PROMPT,
        name="data_analyst_agent",
    )
