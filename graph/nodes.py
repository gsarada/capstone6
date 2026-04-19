from graph.state import AgentState
import json
from agents.image_agent import ImageAgent
from agents.qa_rag_agent import QAAgent
from agents.event_agent import EventAgent
from agents.weather_agent import WeatherAgent
from agents.recommendation_agent import RecommendationAgent
from langchain_core.messages import AIMessage, HumanMessage


# Helper functions
def should_refresh(state: AgentState, new_location: str, new_date: str):
    is_followup = state["is_followup"]
    exists = any(
        d.get('location') == new_location and d.get('date') == new_date for d in state['recommendations_input'])
    if not exists or not is_followup:
        return True
    return False


def get_messages(state: AgentState):
    msg_text = "\n".join([
        f"{msg.content}"
        for msg in state["messages"]
    ]) if state["messages"] else ""
    return msg_text


ROUTER_PROMPT = """
You are an intelligent routing assistant.

Your job:
1. Decide if the current query is a FOLLOW-UP to the previous conversation based on history.
2. If it is a follow-up → reuse the previous intent
3. Otherwise classify the intent

Available intents:
- qa → factual or document-based questions
- image → image generation requests
- recommendation → suggestions, events, activities
- chat → greetings, casual talk

Rules:
- Greetings → chat
- Casual talk → chat
- Follow-up examples:
  - "make it more realistic"
  - "prefer indoor"
  - "what about tomorrow?"
  - "show more like that"
- If follow-up → DO NOT reclassify, reuse previous intent

Return ONLY JSON:

{
  "intent": "<qa | image | recommendation | chat>",
  "is_followup": true/false,
  "response": "<only for chat, else empty>"
}
"""


# Router node to identify the path based on user query
def router(state: AgentState, llm):
    user_input = state["input"]
    messages = state["messages"]
    if len(messages) > 10:
        messages = messages[-10:]
    response = llm.invoke(ROUTER_PROMPT + f"\nquery: {user_input}, history: {get_messages(state)}")
    data = json.loads(response.content)
    if data["is_followup"] and state["decision"]:
        decision = state["decision"]
    else:
        decision = data["intent"]
    return {"decision": decision, "output": data["response"], "is_followup": data["is_followup"],
            "messages": [HumanMessage(content=user_input)]}

def chat_node(state: AgentState):
    return {
        "messages": [AIMessage(content=state.get("output"))]
    }
# Define image generator node
def image_node(state: AgentState):
    image_agent = ImageAgent()
    result = image_agent.create_image(state["input"])
    return {"messages": [AIMessage(content=[result])]}


# Define QA node
def qa_node(state: AgentState, llm):
    qa_agent = QAAgent(llm)
    result = qa_agent.get_response(state["input"], get_messages(state))
    return {"messages": [AIMessage(content=result)]}


# Extract node to extract date and location based on user query
def extract_node(state: AgentState, llm):
    query = state["input"]
    history = get_messages(state)
    new_context = {}
    response = llm.invoke(f""" Extract location and date from the query. Consider chat history while extracting. 
     It might be an immediate followup query. If no location mentioned explicitly assume Singapore.
     If no day or date mentioned assume today. The extracted date should be in yyyy-MM-dd format 
    Query: {query}
    History: {history}
    Return JSON:
    {{ "location": "...", "date": "..." }}
    """)

    data = eval(response.content)

    if should_refresh(state, data["location"], data["date"]):
        event_agent = EventAgent(llm)
        weather_agent = WeatherAgent()
        events = event_agent.get_events(state["input"])
        weather = weather_agent.get_weather(data["location"], data["date"])
        new_context = {
            "location": data["location"],
            "date": data["date"],
            "events": events,
            "weather": weather
        }
    return {"recommendations_input": [new_context]}


# Define recommendation node
def recommendation_node(state: AgentState, llm):
    recommendation_agent = RecommendationAgent(llm)
    output = recommendation_agent.generate(
        state["input"],
        state["recommendations_input"][-1]["weather"],
        state["recommendations_input"][-1]["events"]
    )
    return {"messages": [AIMessage(content=output)]}
