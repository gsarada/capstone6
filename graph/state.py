import operator
from typing import TypedDict, List, Dict, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    input: str
    decision: str
    output: str
    is_followup: bool
    # MEMORY FIELDS
    messages: Annotated[list[BaseMessage], add_messages]
    recommendations_input: Annotated[List[dict], operator.add]
