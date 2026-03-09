from app.services.embeddings import embed_text


def test_embedding_dimension():
    vec = embed_text("BRCA1 gene")
    assert len(vec) == 384
