from langchain.tools import tool
from langchain_core.tools import BaseTool

from document_store import DocumentStore


def build_search_documents_tool(
    document_store: DocumentStore, authenticated_user: str
) -> BaseTool:
    """
    Return a search_documents tool with the authenticated user baked in.
    """

    @tool
    def search_documents(query: str) -> str:
        """
        Search the customer's refund documents by keyword.
        Pass a short query of the words you want to find, such as a customer name or "refund".
        Returns the text of each matching document.
        """

        documents = document_store.search(query, authenticated_user)

        if not documents:
            return "No documents found."
        return "\n".join(document["text"] for document in documents)

    return search_documents
