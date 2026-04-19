import os, logging
import streamlit as st
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from graph.graph_builder import build_graph
from vector_helper import VectorStoreHelper
import transformers

# Set verbosity to only show errors
transformers.logging.set_verbosity_error()

def display_message(message):
    role = "user" if isinstance(message, HumanMessage) else "assistant"
    content = message.content
    if isinstance(content, list) and len(content) > 0 and isinstance(content[0], dict) \
            and "image_url" in content[0]:
        # Display image
        st.chat_message(role).image(
            content[0]["image_url"],
            caption="Generated Image",
        )
    else:
        # Display response content
        st.write(content)


if "app" not in st.session_state:
    # Create model
    llm = ChatOpenAI(
        api_key=os.getenv('openai_api_key'),
        model="gpt-5.4-nano"
    )
    # Initialize memory
    memory = MemorySaver()
    # Build graph
    app = build_graph(llm, memory)
    # Store in state
    st.session_state.app = app
    st.session_state.memory = memory
    st.session_state.llm = llm

app = st.session_state.app
# ---- Init ----
st.set_page_config(page_title="AI Assistant", layout="wide")

st.title("Multi-Agent AI Assistant")

# ---- Session State ----
if "graph_state" not in st.session_state:
    st.session_state.graph_state = {"input": "", "decision": "", "messages": [], "recommendations_input": []}

if "thread_id" not in st.session_state:
    session_id = os.urandom(16).hex()
    st.session_state.thread_id = f"user_{session_id}"

# ---- File Upload ----
st.sidebar.header("Upload Documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload PDFs or docx or text files",
    accept_multiple_files=True
)

if st.sidebar.button("Ingest Documents"):
    if uploaded_files:
        with st.spinner("Processing documents..."):
            vector_helper = VectorStoreHelper()
            vector_helper.ingest_files(uploaded_files)
        st.sidebar.success("Documents ingested successfully!")
    else:
        st.sidebar.warning("Upload files first.")

# ---- Chat UI ----
for msg in st.session_state.graph_state.get("messages", []):
    display_message(msg)

user_input = st.chat_input("Do not simply say Hi! Ask something...")

if user_input:
    # Display user message
    st.chat_message("user").write(user_input)

    # ---- Invoke Graph ----
    config = {"configurable": {"thread_id": st.session_state.thread_id}}

    result = app.invoke(
        {
            "input": user_input,
        },
        config=config
    )

    msg = result["messages"][-1]
    # Display assistant
    display_message(msg)
    state_snapshot = app.get_state(config)
    full_state = state_snapshot.values
    st.session_state.graph_state = full_state
