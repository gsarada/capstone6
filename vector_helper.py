#from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from document_helper import get_documents


class VectorStoreHelper:
    def __init__(self):
        self.vstore = Chroma(
            collection_name="doc_collection",
            embedding_function=HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"),
            persist_directory="data/chroma_db"
        )

    def get_retriever(self):
        return self.vstore.as_retriever()

    def ingest_files(self, uploaded_files):
        for file in uploaded_files:
            file_path = f"data/{file.name}"

            with open(file_path, "wb") as f:
                f.write(file.getbuffer())
            documents = get_documents(file.name)
            self.vstore.add_documents(documents=documents)

    def search_documents(self, query):
        results = self.vstore.similarity_search_with_relevance_scores(query, k=2)
        for doc in results:
            print(f'Results for query {query} - {doc}\n')
        return results
