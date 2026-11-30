import os
from functools import lru_cache
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter


@lru_cache(maxsize=1)
def load_vector_store() -> FAISS:
    """
    Load PDFs from KNOWLEDGE_BASE_DIR and build a local FAISS index once
    per running process. Restart the process after changing source PDFs.
    """
    data_dir = Path(os.getenv("KNOWLEDGE_BASE_DIR", "data"))
    pdf_paths = sorted(data_dir.glob("*.pdf"))

    if not pdf_paths:
        raise FileNotFoundError(
            f"No PDF files found in '{data_dir}'. Add authorized policy/FAQ PDFs."
        )

    documents = []
    for pdf_path in pdf_paths:
        documents.extend(PyPDFLoader(str(pdf_path)).load())

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120,
    )
    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("The PDF files did not produce any text chunks.")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    return FAISS.from_documents(chunks, embeddings)


def retrieve_context(query: str, k: int = 4) -> str:
    """Retrieve the most relevant PDF chunks for a customer query."""
    vector_store = load_vector_store()
    documents = vector_store.similarity_search(query, k=k)

    return "\n\n---\n\n".join(
        f"Source: {doc.metadata.get('source', 'knowledge base')}\n{doc.page_content}"
        for doc in documents
    )
