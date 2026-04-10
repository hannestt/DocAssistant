from openai import OpenAI
from .state import AgentState

_client = OpenAI()

SYNTHESIS_PROMPT = """\
You are a helpful assistant. Answer the user's question using only the provided context.
Be concise and factual. If the context does not contain enough information, say so.

Question: {question}

Context:
{context}
"""


def synthesis_agent(state: AgentState) -> dict:
    """
    Generates the final answer from retrieved chunks or analysis result.

    Reads:  state['question'], state['retrieved_chunks'] or state['analysis_result']
    Writes: state['answer']
    """
    if state.get("retrieved_chunks"):
        context = "\n\n".join(
            f"[chunk {c['chunk_index']}, score {c['score']}]\n{c['text']}"
            for c in state["retrieved_chunks"]
        )
    else:
        context = state.get("analysis_result", "No context available.")

    response = _client.chat.completions.create(
        model="gpt-4o-mini",
        max_tokens=512,
        messages=[
            {
                "role": "user",
                "content": SYNTHESIS_PROMPT.format(
                    question=state["question"],
                    context=context,
                ),
            }
        ],
    )

    return {"answer": response.choices[0].message.content.strip()}
