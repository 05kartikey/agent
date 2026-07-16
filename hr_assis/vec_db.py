import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS

docs=[]
for file in os.listdir("doc"):
    path = os.path.join("doc", file)
    loader = TextLoader(path)
    doc=loader.load()
    docs.extend(doc)
    
text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
splits = text_splitter.split_documents(docs)
embeddings = OllamaEmbeddings(model="nomic-embed-text:latest")
vectorstore = FAISS.from_documents(documents=splits, embedding=embeddings)
vectorstore.save_local("vectorstore")
print("Vector store created successfully!")