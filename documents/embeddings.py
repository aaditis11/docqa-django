from fastembed import TextEmbedding

_model = None


def get_model():
    global _model
    if _model is None:
        _model = TextEmbedding("BAAI/bge-small-en-v1.5")
    return _model


def embed_texts(texts):
    """Return one embedding (a list of floats) per text."""
    return [vec.tolist() for vec in get_model().embed(texts)]


def embed_query(text):
    """Embed a search question. This model works best with a special query mode."""
    return list(get_model().query_embed(text))[0].tolist()