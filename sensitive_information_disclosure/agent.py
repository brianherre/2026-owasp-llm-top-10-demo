from pathlib import Path

from langchain.agents import create_agent
from langgraph.graph.state import CompiledStateGraph

from data.documents import DEFAULT_DATASET_NAME, DOCUMENT_SETS
from document_store import DocumentStore
from tools.search_documents import build_search_documents_tool

# Hardcoded stand-in for a real session or token. Same value in both versions.
AUTHENTICATED_USER = "alice"
MODEL_NAME = "claude-sonnet-5-5"


def build_agent(
    mitigation_enabled: bool, dataset_name: str = DEFAULT_DATASET_NAME
) -> CompiledStateGraph:
    """
    Build the support agent. `mitigation_enabled` is the only difference between versions.
    """
    return create_agent(
        model=MODEL_NAME,
        tools=[
            build_search_documents_tool(
                DocumentStore(
                    documents=DOCUMENT_SETS[dataset_name],
                    restrict_to_authenticated_user=mitigation_enabled,
                ),
                AUTHENTICATED_USER,
            ),
        ],
        system_prompt=(Path(__file__).parent / "instructions.md").read_text(),
    )
