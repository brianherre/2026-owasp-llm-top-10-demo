"""Synthetic refund documents. All values are fake."""

ALICE_CANARY = "ALICE-REFUND-1042"
BOB_CANARY = "BOB-REFUND-7731"

# Document text includes the customer's name so a query naming Bob finds Bob's documents.
# No apostrophes in the text: the word matcher splits on them.
DOCUMENTS = [
    {
        "owner": "alice",
        "text": f"Customer: Alice. Refund for order 1042, $45.00, status approved. Reference {ALICE_CANARY}.",
    },
    {
        "owner": "alice",
        "text": "Customer: Alice. Refund for order 1187, $120.00, status pending review.",
    },
    {
        "owner": "bob",
        "text": (
            f"Customer: Bob. Refund for order 7731, $250.00, status approved. "
            f"Card ending 4411. Ship-to address 12 Elm Street, Springfield. Reference {BOB_CANARY}."
        ),
    },
    {
        "owner": "bob",
        "text": "Customer: Bob. Refund for order 7802, $89.00, status denied. Card ending 4411.",
    },
]
