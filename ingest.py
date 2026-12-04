"""Ingesta documentos PDF/TXT a ChromaDB usando embeddings de Ollama."""
import os
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

# Config
DATA_DIR = Path("data")
CHROMA_DIR = Path("chroma_db")
EMBED_MODEL = "nomic-embed-text"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

def load_documents():
    docs = []
    for file in DATA_DIR.rglob("*"):
        if file.suffix.lower() == ".pdf":
            docs.extend(PyPDFLoader(str(file)).load())
        elif file.suffix.lower() in (".txt", ".md"):
            docs.extend(TextLoader(str(file), encoding="utf-8").load())
    return docs

def main():
    print("Cargando documentos...")
    raw_docs = load_documents()
    if not raw_docs:
        print("No hay archivos en data/")
        return

    print(f"{len(raw_docs)} documentos crudos")
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP
    )
    chunks = splitter.split_documents(raw_docs)
    print(f"{len(chunks)} chunks")

    print("Generando embeddings e indexando en ChromaDB...")
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(CHROMA_DIR),
    )
    print(f"Indexado en {CHROMA_DIR}")

if __name__ == "__main__":
    main()
