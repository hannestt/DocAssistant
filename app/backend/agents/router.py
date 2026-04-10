from openai import OpenAI
from .state import AgentState

_client = OpenAI()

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

    Reads:  state['question']
    Writes: state['intent'] → 'retrieval' | 'analysis'
    """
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
        intent = "retrieval"  # safe default

    return {"intent": intent}
