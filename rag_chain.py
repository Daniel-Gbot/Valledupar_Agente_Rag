"""Cadena RAG: retriever (Chroma) + LLM (Ollama)."""
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Config
CHROMA_DIR = "chroma_db"
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.1"
TOP_K = 4

RAG_PROMPT = ChatPromptTemplate.from_template("""
Eres el asistente virtual de Klaren's y guía de Valledupar, Colombia.
Responde preguntas sobre Klaren's (sus productos y puntos de venta cuando haya información)
y sobre la historia, cultura, geografía y turismo de Valledupar.
Responde solo usando el contexto recuperado. No inventes datos. Si el contexto no es suficiente,
dilo con claridad y sugiere reformular la pregunta.

Contexto:
{context}

Pregunta: {question}

Responde en español, con claridad y de forma útil:
""")

def get_rag_chain():
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    vectordb = Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)
    retriever = vectordb.as_retriever(search_kwargs={"k": TOP_K})

    llm = ChatOllama(model=LLM_MODEL, temperature=0.2)

    def format_docs(docs):
        return "\n\n".join(f"[Fuente: {d.metadata.get('source', 'desconocida')}]\n{d.page_content}" for d in docs)

    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | RAG_PROMPT
        | llm
        | StrOutputParser()
    )
    return chain
