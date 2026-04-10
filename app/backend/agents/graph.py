from langgraph.graph import StateGraph, END

from .state import AgentState
from .router import router_agent
from .retrieval import retrieval_agent, set_dependencies as set_retrieval_deps
from .analysis import analysis_agent, set_dependencies as set_analysis_deps
from .synthesis import synthesis_agent


def route_by_intent(state: AgentState) -> str:
    """Conditional edge — returns next node name based on intent."""
    return state["intent"]  # 'retrieval' or 'analysis'


def build_graph(vector_store=None, embedder=None, code_runner=None):
    """
    Build and compile the agent graph.

    Args:
        vector_store: QdrantStore instance for the Retrieval Agent.
        embedder: Embedder instance for query embedding.
        code_runner: CodeRunner instance for the Analysis Agent.

    Returns:
        Compiled LangGraph runnable.
    """
    if vector_store and embedder:
        set_retrieval_deps(vector_store=vector_store, embedder=embedder)

    if code_runner:
        set_analysis_deps(code_runner=code_runner)

    builder = StateGraph(AgentState)

    builder.add_node("router", router_agent)
    builder.add_node("retrieval", retrieval_agent)
    builder.add_node("analysis", analysis_agent)
    builder.add_node("synthesis", synthesis_agent)

    builder.set_entry_point("router")

    builder.add_conditional_edges(
        "router",
        route_by_intent,
        {
            "retrieval": "retrieval",
            "analysis": "analysis",
        },
    )

    builder.add_edge("retrieval", "synthesis")
    builder.add_edge("analysis", "synthesis")
    builder.add_edge("synthesis", END)

    return builder.compile()
