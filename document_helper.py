from langchain_community.document_loaders import PyPDFLoader,  Docx2txtLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
import re
import os

def preprocess_documents(documents):
    for doc in documents:
        doc.page_content = re.sub(r'[^a-zA-Z0-9 \n.]', '', doc.page_content)
        doc.page_content = re.sub(r'\.+', '.', doc.page_content)
    return documents

def split_documents(documents):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000,
                                                   chunk_overlap=200)
    documents = text_splitter.split_documents(documents)
    return documents

def print_documents(documents):
    for document in documents:
        print(f'Document text - {document.page_content}\n')

def load_documents(file_name, path_prefix="data"):
    # 1. Select the appropriate loader based on extension
    file_path = os.path.join(path_prefix, file_name)
    if file_name.endswith(".pdf"):
        loader = PyPDFLoader(file_path)
    elif file_name.endswith(".docx"):
        loader = Docx2txtLoader(file_path)
    elif file_name.endswith(".txt"):
        loader = TextLoader(file_path)
    else:
        raise ValueError("Unsupported file format")

    # 3. Load and create Document objects
    documents = loader.load()

    # Cleanup temporary file
    return documents

def get_documents(file_name):
    documents = load_documents(file_name)
    documents = preprocess_documents(documents)
    documents = split_documents(documents)
    return documents
