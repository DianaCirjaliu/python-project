import re

import voyageai

from api.config import settings

client = voyageai.Client(api_key=settings.my_api_key)


def chunk_by_char(text, chunk_size=150, chunk_overlap=20):
    chunks = []
    start_idx = 0
    while start_idx < len(text):
        end_idx = min(start_idx + chunk_size, len(text))
        chunks.append(text[start_idx:end_idx])
        start_idx = end_idx - chunk_overlap if end_idx < len(text) else len(text)
    return chunks


def chunk_by_sentence(text, max_sentences_per_chunk=3, overlap_sentences=1):
    """Split text into groups of sentences with one-sentence overlap."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks = []
    start_idx = 0

    while start_idx < len(sentences):
        end_idx = min(start_idx + max_sentences_per_chunk, len(sentences))
        chunks.append(" ".join(sentences[start_idx:end_idx]))
        start_idx += max_sentences_per_chunk - overlap_sentences
        if start_idx < 0:
            start_idx = 0

    return chunks


def chunk_by_section(document_text):
    return [s.strip() for s in re.split(r"\n##", document_text) if s.strip()]


def embed(texts: list[str], model: str = "voyage-4") -> list[list[float]]:
    result = client.embed(texts, model=model, input_type="document")
    return result.embeddings


def log_chunks_and_embeddings(chunks: list[str], embeddings: list[list[float]]) -> None:
    for i, chunk in enumerate(chunks):  # Sters [str]
        print(f"Chunk {i + 1}: ")
        if i < len(embeddings):
            print(f"Embedding (primele 5 valori): {embeddings[i][:5]}")
        print("-" * 60)
        print(chunk)
        print("\n")
