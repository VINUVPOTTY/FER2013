import ollama

def ask_question(question, context):

    if not context or not context.strip():
        raise ValueError("No context available to answer the question.")

    prompt = f"""
You are a website assistant.

Answer ONLY from the provided context.

If the answer is not found in the context,
reply:
I could not find that information on the website.

Context:
{context}

Question:
{question}
"""

    try:
        response = ollama.chat(
            model="llama3.2",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
    except Exception as e:
        raise RuntimeError(f"LLM request failed: {e}") from e

    return response["message"]["content"]