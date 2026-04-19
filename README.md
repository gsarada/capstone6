# Multi-Agent AI Assistant (LangGraph + Streamlit)

## 🚀 Overview

This project is a **multi-agent conversational AI system** that intelligently routes user queries to specialized agents for:

* 💬 General chat & greetings
* 📄 Document-based Q&A (RAG)
* 🖼️ Image generation
* 🎯 Event recommendations (based on weather + event data)

It is built using **LangGraph**, **LangChain**, and **Streamlit**, with support for **short stateful conversations** and **document ingestion**.

---

## 🧠 Key Features

* **Intent-based routing** using an LLM-powered router
* **Follow-up awareness** (reuses previous context/intent)
* **Retrieval-Augmented Generation (RAG)** with document uploads
* **Multi-modal responses** (text + images)
* **Context-aware recommendations** (events + weather)
* **Stateful memory** using LangGraph checkpointer
* **Streamlit UI** for interactive chat and file uploads

---

## 🏗️ System Architecture

```
User Input
   ↓
Router Agent
   ├── Chat Agent (greetings, small talk)
   ├── QA Agent (RAG over uploaded documents)
   ├── Image Agent (image generation)
   └── Recommendation Pipeline
           ├── Event Agent (LLM → SQL → DB)
           ├── Weather Agent (API)
           └── Recommendation Agent (LLM synthesis)
```

---

## ⚙️ Tech Stack

* **LLM**: OpenAI / compatible models (via LangChain)
* **Orchestration**: LangGraph
* **UI**: Streamlit
* **Vector Store**: FAISS / Chroma
* **Embeddings**: Huggingface Embeddings
* **Document Loaders**: PDF, DOCX, TXT
* **State Management**: LangGraph + MemorySaver

---

## 📂 Project Structure

```
.
├── app.py                      # Streamlit UI
├── controller.py               # python class to run the program from console
├── graph/
├── ├── __init__.py             # initialization - Load .env and setup database
│   ├── graph_builder.py        # LangGraph construction
│   ├── nodes.py                # Graph nodes
│   └── state.py                # State definitions
├── agents/
│   ├── __init__.py
│   ├── event_agent.py
│   ├── image_agent.py
│   ├── qa_rag_agent.py
│   ├── weather_agent.py
│   └── recommendation_agent.py
├── data/
│   └── *.db                    # All db's and uploaded documents sit here
├── .env                        # set api keys (weatherapi, bing, openai api keys)
├── __init__.py
├── document_helper.py          # File loading and document creation utilities
├── db_helper.py                # Chroma Db create and query utilities
├── vector_helper.py            # Vector store utilities
└── requirements.txt
```

---

## 🔄 Workflow

### 1. User Query Handling

1. User submits a query via Streamlit
2. Router agent:

    * Classifies intent (`qa`, `image`, `recommendation`, `chat`)
    * Detects follow-up queries
3. Routes to appropriate agent

---

### 2. Recommendation Flow

```
Query → Extract (location/date)
      → Event Agent (SQL generation + DB query)
      → Weather Agent (API)
      → Recommendation Agent (LLM)
```

---

### 3. RAG Flow

```
Upload Docs → Ingest → Vector Store
Query → Retriever → Context → LLM → Answer
```

---

## 📥 Document Upload & Ingestion

Users can upload files via the UI:

* Supported formats: PDF, DOCX, TXT
* Processing pipeline:

    * Load documents
    * Chunk text
    * Generate embeddings
    * Store in vector DB

---

## 💾 State Management

The system uses LangGraph state:

### Key Concepts:

* `messages` → conversation memory
* `recommendations_input` → cached event + weather context
* `decision` → routing decision

---

## 🔁 Follow-up Handling

* Detects conversational continuity
* Reuses previous intent when appropriate
* Avoids unnecessary recomputation (e.g., re-fetching events)

---

## 🧪 Running the Application

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 2. Set environment variables in .env file. Create a file with below entries.

```  
cookie_u='bing image create cookie_u fetched from browser'
cookie_srchhpgusr='bing image create cookie_srchhpgusr fetched from browser'
weather_api_key=your_key_here
openai_api_key=your_key_here
```

---

### 3. Run Streamlit app

```bash
streamlit run app.py
```

---

## 🐞 Debugging Tips

* Ensure `thread_id` remains constant per session
* Check state: inspect full graph state for messages, decision and recommendations 
* Verify nodes return messages correctly
* Check SQL safety (only `SELECT` allowed)

---
## 💡 Summary

This project demonstrates how to build a **stateful, multi-agent AI system** combining:

* LLM orchestration
* Retrieval systems
* Tool integration
* Interactive UI

It serves as a strong foundation for building **real-world AI assistants**.

---
