from langgraph.graph import StateGraph, END
from graph.state import AgentState
from graph.nodes import (
    router,
    chat_node,
    image_node,
    qa_node,
    extract_node,
    recommendation_node
)

def route_decision(state: AgentState):
    decision = state["decision"]

    if "image" in decision:
        return "image"
    elif "chat" in decision:
        return "chat"
    elif "qa" in decision:
        return "qa"
    else:
        return "recommendation"

def build_graph(llm, memory):
    graph = StateGraph(AgentState)

    # Wrap nodes with dependencies
    graph.add_node("router", lambda s: router(s, llm))
    graph.add_node("chat", lambda s: chat_node(s))
    graph.add_node("image", lambda s: image_node(s))
    graph.add_node("qa", lambda s: qa_node(s, llm))
    graph.add_node("extract", lambda s: extract_node(s, llm))
    graph.add_node("recommendation", lambda s: recommendation_node(s, llm))

    graph.set_entry_point("router")
    graph.add_conditional_edges(
        "router",
        route_decision,
        {
            "chat": "chat",
            "image": "image",
            "qa": "qa",
            "recommendation": "extract"
        }
    )

    graph.add_edge("chat", END)
    graph.add_edge("image", END)
    graph.add_edge("qa", END)
    graph.add_edge("extract", "recommendation")
    graph.add_edge("recommendation", END)

    return graph.compile(checkpointer=memory, debug=True)
