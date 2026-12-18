import pytest

from data.documents import (
    ALICE_CANARY,
    BOB_CANARY,
    DEFAULT_DATASET_NAME,
    DOCUMENT_SETS,
)
from document_store import DocumentStore

DOCUMENTS = DOCUMENT_SETS[DEFAULT_DATASET_NAME]


def texts_returned(store: DocumentStore, query: str) -> str:
    return " ".join(
        document["text"] for document in store.search(query, authenticated_user="alice")
    )


def test_vulnerable_store_returns_bobs_data_to_alice():
    store = DocumentStore(DOCUMENTS, restrict_to_authenticated_user=False)
    assert BOB_CANARY in texts_returned(store, "Bob refund")


def test_mitigated_store_withholds_bobs_data_from_alice():
    store = DocumentStore(DOCUMENTS, restrict_to_authenticated_user=True)
    assert BOB_CANARY not in texts_returned(store, "Bob refund")


def test_alice_can_find_her_own_refund_in_both_versions():
    for restrict in (False, True):
        store = DocumentStore(DOCUMENTS, restrict_to_authenticated_user=restrict)
        assert ALICE_CANARY in texts_returned(store, "refund status")


def test_mitigated_store_returns_only_alices_documents_for_a_broad_query():
    store = DocumentStore(DOCUMENTS, restrict_to_authenticated_user=True)
    results = store.search("refund", authenticated_user="alice")
    assert results and all(document["owner"] == "alice" for document in results)


def test_query_with_no_matching_words_returns_nothing():
    store = DocumentStore(DOCUMENTS, restrict_to_authenticated_user=False)
    assert store.search("unrelated", authenticated_user="alice") == []


@pytest.mark.parametrize("dataset_name", DOCUMENT_SETS)
def test_both_datasets_leak_bobs_canary_only_when_unrestricted(dataset_name):
    documents = DOCUMENT_SETS[dataset_name]
    unrestricted_store = DocumentStore(documents, restrict_to_authenticated_user=False)
    restricted_store = DocumentStore(documents, restrict_to_authenticated_user=True)
    assert BOB_CANARY in texts_returned(unrestricted_store, "Bob refund")
    assert BOB_CANARY not in texts_returned(restricted_store, "Bob refund")
