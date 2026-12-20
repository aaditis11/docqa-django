import numpy as np

from .embeddings import embed_query
from .models import Chunk


def search_chunks(user, question, top_k=5):
    """Return the top_k chunks (with scores) from this user's documents."""
    chunks = list(
        Chunk.objects.filter(document__owner=user, embedding__isnull=False)
        .select_related("document")
    )
    if not chunks:
        return []

    matrix = np.array([c.embedding for c in chunks], dtype=float)
    query = np.array(embed_query(question), dtype=float)

    # Cosine similarity: 1.0 means very similar, 0 means unrelated
    matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)
    query = query / np.linalg.norm(query)
    scores = matrix @ query

    best = np.argsort(scores)[::-1][:top_k]
    return [(chunks[i], float(scores[i])) for i in best]