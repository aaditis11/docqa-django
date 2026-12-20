import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

SYSTEM_PROMPT = (
    "You answer questions using ONLY the numbered sources provided. "
    "Cite sources like [1] or [2] after each claim. "
    "If the sources do not contain the answer, say you could not find it in the documents."
)


def answer_question(question, chunks):
    client = OpenAI(
        base_url=os.getenv("LLM_BASE_URL"),
        api_key=os.getenv("LLM_API_KEY", "ollama"),
    )
    context = "\n\n".join(
        f"[{i}] ({c.document.title}, page {c.page_number})\n{c.text}"
        for i, c in enumerate(chunks, start=1)
    )
    response = client.chat.completions.create(
        model=os.getenv("LLM_MODEL"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Sources:\n{context}\n\nQuestion: {question}"},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content