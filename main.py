"""Edit this file. Use only Python's standard library and the supplied ask function.
The reviewer may pass different documents and questions. Never read the test CSV here.
"""

def answer(question: str, docs: str, ask) -> str:
    """Check the evidence first, then write the reply. Uses two calls."""
    notes = ask(
        "Do not answer yet. Check the evidence for the customer's question.\n"
        "1. List every policy that could affect the answer, including exceptions and updates.\n"
        "2. For each condition in them, say if the customer stated it. Never assume an unstated fact.\n"
        "3. List any policies that disagree with each other.\n"
        "4. Decide one: CLEAR (every possible case gives the same answer), "
        "MISSING (an unstated fact would change the answer) or "
        "CONFLICT (a disagreement between policies would change the answer).\n\n"
        f"Policies:\n{docs}\n\nQuestion: {question}"
    )
    return ask(
        "You are a shop's help chatbot. Reply in one or two short sentences, using only the policies.\n"
        "If CLEAR, answer directly. If MISSING, do not promise yes or no: say what it depends on "
        "and ask for that detail. If CONFLICT, say the policies disagree, give both versions "
        "and do not pick one.\n"
        "Write only the message to the customer.\n\n"
        f"Policies:\n{docs}\n\nQuestion: {question}\n\nEvidence check:\n{notes}"
    )