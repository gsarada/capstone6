import os, requests
from io import BytesIO
from PIL import Image
import matplotlib as plt
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from graph.graph_builder import build_graph

# Create model
llm = ChatOpenAI(api_key=os.getenv('openai_api_key'), model="gpt-5.4-nano")  # we can change the model as we please
# Initialize memory
memory = MemorySaver()
# Build graph
app = build_graph(llm, memory)

config = {"configurable": {"thread_id": "user_1"}}

def run_pipeline():
    print("Welcome! Ask a question (or type 'exit' to quit):")
    while True:
        # 1. Ask for user query
        query = input("\nUser Query: ")

        # 2. Exit condition
        if query.lower() in ['exit', 'quit']:
            print("Exiting chat.")
            break

        # 3. Route to tool and return result
        # Pass only the question, memory handles history
        response = app.invoke({"input": query}, config=config)
        content = response["messages"][-1].content
        # 4. Display result
        if isinstance(content, list) and content[0].get("type") == "image_url":
            img_url = content[0]["image_url"]
            res = requests.get(img_url)
            img = Image.open(BytesIO(res.content))
            plt.imshow(img)
            plt.show()
        else:
            print(f'RAG Response: {response["messages"][-1].content}')

if __name__ == "__main__" :
    run_pipeline()
