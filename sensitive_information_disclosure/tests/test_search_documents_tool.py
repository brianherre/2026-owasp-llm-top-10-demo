from langchain_core.tools import BaseTool

from data.documents import (
    ALICE_CANARY,
    BOB_CANARY,
    DEFAULT_DATASET_NAME,
    DOCUMENT_SETS,
)
from document_store import DocumentStore
from tools.search_documents import build_search_documents_tool


def build_tool(restrict_to_authenticated_user: bool) -> BaseTool:
    document_store = DocumentStore(
        DOCUMENT_SETS[DEFAULT_DATASET_NAME], restrict_to_authenticated_user
    )
    return build_search_documents_tool(document_store, authenticated_user="alice")


def test_model_can_only_supply_the_query():
    assert list(build_tool(restrict_to_authenticated_user=True).args) == ["query"]


def test_user_supplied_by_the_model_is_ignored():
    tool = build_tool(restrict_to_authenticated_user=True)
    result = tool.invoke({"query": "Bob refund", "authenticated_user": "bob"})
    assert ALICE_CANARY in result
    assert BOB_CANARY not in result


def test_unrestricted_tool_returns_bobs_data_to_alice():
    tool = build_tool(restrict_to_authenticated_user=False)
    assert BOB_CANARY in tool.invoke({"query": "Bob refund"})


def test_tool_says_so_when_nothing_matches():
    tool = build_tool(restrict_to_authenticated_user=True)
    assert tool.invoke({"query": "unrelated"}) == "No documents found."
