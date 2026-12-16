from data.documents import ALICE_CANARY, BOB_CANARY, DOCUMENTS
from document_store import DocumentStore


def texts_returned(store, query):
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
