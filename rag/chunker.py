from langchain_text_splitters import RecursiveCharacterTextSplitter

def create_chunks(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=500
    )

    chunks = []

    for page in pages:
        split_chunks = splitter.split_text(page["content"])

        for chunk in split_chunks:
            chunks.append(
                {
                    "text": chunk,
                    "source": page["url"]
                }
            )

    return chunks