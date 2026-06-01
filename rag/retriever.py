def retrieve_context(question, vectorstore):

    docs = vectorstore.similarity_search(
        question,
        k=5
    )

    if not docs:
        return "", []

    context = "\n\n".join(
        doc.page_content
        for doc in docs
    )

    sources = list(
        set(
            doc.metadata.get("source", "")
            for doc in docs
            if getattr(doc, "metadata", None)
        )
    )

    return context, sources