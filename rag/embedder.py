from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

def create_vector_store(chunks):

    if not chunks:
        raise ValueError("No chunks received")

    filtered_chunks = [
        chunk
        for chunk in chunks
        if chunk.get("text", "").strip()
    ]

    if not filtered_chunks:
        raise ValueError("No valid text found")

    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    texts = [chunk["text"] for chunk in filtered_chunks]
    metadatas = [
        {"source": chunk.get("source", "")}
        for chunk in filtered_chunks
    ]

    return FAISS.from_texts(
        texts=texts,
        embedding=embedding_model,
        metadatas=metadatas
    )