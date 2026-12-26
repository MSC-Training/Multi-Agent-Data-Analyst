
from langchain.messages import HumanMessage

from .agents.agent import create_data_analyst_agent
from .db.connection import open_pool, close_pool


def run_agent(agent, question: str) -> str:
    """Send a user question to the data analyst agent and return its answer."""

    response = agent.invoke(
        {"messages": [HumanMessage(content=question)]}
    )

    messages = response.get("messages", [])

    for message in reversed(messages):
        if message.type == "ai" and message.content:
            return str(message.content)

    return "The agent did not return a response."


def main() -> None:
    """Run the interactive terminal interface."""

    print("\nNorthwind Data Analyst")
    print("Ask questions about the database.")
    print("Type 'exit' or 'quit' to close the application.\n")

    open_pool()

    try:
        agent = create_data_analyst_agent()

        while True:
            try:
                question = input("You: ").strip()

                if question.lower() in {"exit", "quit"}:
                    print("Goodbye!")
                    break

                if not question:
                    continue

                answer = run_agent(agent, question)
                print(f"\nAgent: {answer}\n")

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break

            except Exception as error:
                print(f"\nError: {error}\n")

    finally:
        close_pool()


if __name__ == "__main__":
    main()
