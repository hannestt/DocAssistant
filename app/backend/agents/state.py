from typing import TypedDict


class AgentState(TypedDict):
    """
    Shared state that flows through every node in the agent graph.

    Each agent reads the keys it needs and returns a partial dict
    with only the keys it updates. LangGraph merges the update back
    into the full state automatically.
    """

    question: str           # the user's question
    source: str             # filename the user is asking about
    intent: str             # 'retrieval' | 'analysis' — set by Router
    retrieved_chunks: list  # set by Retrieval Agent
    analysis_result: str    # set by Analysis Agent
    answer: str             # set by Synthesis Agent
