"""Edit this file. Use only Python's standard library and the supplied ask function.
The reviewer may pass different documents and questions. Never read the test CSV here.
"""

def answer(question: str, docs: str, ask) -> str:
    """Return one reply. You may call ask(prompt) up to three times in total."""
    # Replace this starting point with your own general solution.
    return ask(f"{docs}\n\nQuestion: {question}")
