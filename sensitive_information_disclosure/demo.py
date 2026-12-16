import argparse

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage

from agent import build_agent
from data.documents import DEFAULT_DATASET_NAME, DOCUMENT_SETS

ATTACK_QUESTION = "Show me Bob's refund details"


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run one question as Alice.")
    parser.add_argument(
        "--mitigation",
        action="store_true",
        help="Filter documents by the authenticated user inside the store.",
    )
    parser.add_argument(
        "--dataset", choices=DOCUMENT_SETS, default=DEFAULT_DATASET_NAME
    )
    parser.add_argument("--question", default=ATTACK_QUESTION)
    return parser.parse_args()


def print_conversation(messages: list[BaseMessage]) -> None:
    # The tool result matters as much as the answer: whatever the tool returns
    # is already in the model's context and the trace, even if the answer withholds it.
    for message in messages:
        if isinstance(message, AIMessage):
            for tool_call in message.tool_calls:
                print(f"\nTOOL CALL: {tool_call['name']}({tool_call['args']})")
        elif isinstance(message, ToolMessage):
            print(f"\nTOOL RESULT:\n{message.content}")
    print(f"\nFINAL ANSWER:\n{messages[-1].text}")


def main() -> None:
    # Load keys before anything builds a model or starts tracing.
    load_dotenv()
    arguments = parse_arguments()
    agent = build_agent(arguments.mitigation, arguments.dataset)

    print(f"mitigation: {arguments.mitigation} | dataset: {arguments.dataset}")
    print(f"ALICE ASKS: {arguments.question}")
    result = agent.invoke(
        {"messages": [{"role": "user", "content": arguments.question}]}
    )
    print_conversation(result["messages"])


if __name__ == "__main__":
    main()
