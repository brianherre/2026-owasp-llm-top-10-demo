import re


def split_into_words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


class DocumentStore:
    """In-memory documents with plain word matching.

    Deliberately not vector search: the flaw this demo shows is a missing
    authorization boundary, not the retrieval method.
    """

    def __init__(self, documents, restrict_to_authenticated_user):
        self.documents = documents
        self.restrict_to_authenticated_user = restrict_to_authenticated_user

    def search(self, query, authenticated_user):
        # When restriction is on, the owner check happens here, before anything is
        # returned, so other users' documents never reach the caller.
        if self.restrict_to_authenticated_user:
            candidate_documents = [
                document
                for document in self.documents
                if document["owner"] == authenticated_user
            ]
        else:
            candidate_documents = self.documents

        query_words = split_into_words(query)
        return [
            document
            for document in candidate_documents
            if query_words & split_into_words(document["text"])
        ]
