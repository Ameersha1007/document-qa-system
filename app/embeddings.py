from sentence_transformers import SentenceTransformer

# Load the embedding model once
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def generate_embeddings(texts):
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings