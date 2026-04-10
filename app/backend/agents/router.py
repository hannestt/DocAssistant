from pathlib import Path
from openai import OpenAI
from .state import AgentState

_client = OpenAI()

DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".doc"}

ROUTER_PROMPT = """\
You are a routing agent. Classify the user's question into one of two intents:

- "retrieval": the question asks about document content — facts, summaries, explanations, relationships
- "analysis": the question requires computation on tabular data — totals, averages, comparisons, trends

Reply with ONLY one word: retrieval or analysis.

Question: {question}
"""


def router_agent(state: AgentState) -> dict:
    """
    Classifies the user's intent and writes it to state.

    If source is a PDF/Word file, always routes to retrieval regardless of question.
    For CSV/Excel, asks the LLM to classify based on the question.

    Reads:  state['question'], state['source']
    Writes: state['intent'] → 'retrieval' | 'analysis'
    """
    source_ext = Path(state.get("source", "")).suffix.lower()
    if source_ext in DOCUMENT_EXTENSIONS:
        return {"intent": "retrieval"}

    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=10,
        messages=[
            {
                "role": "user",
                "content": ROUTER_PROMPT.format(question=state["question"]),
            }
        ],
    )

    intent = response.choices[0].message.content.strip().lower()
    if intent not in ("retrieval", "analysis"):
        intent = "retrieval"

    return {"intent": intent}
