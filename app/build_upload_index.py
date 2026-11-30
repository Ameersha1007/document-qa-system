
import json
from pathlib import Path

import faiss
import numpy as np

from app.pdf_loader import extract_text_from_pdf
from app.chunking import chunk_text
from app.embeddings import generate_embeddings


PROJECT_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = PROJECT_DIR / "uploads"


def build_index(pdf_path):
    pdf_path = Path(pdf_path)

    documents = extract_text_from_pdf(str(pdf_path))

    if not documents:
        raise ValueError("No extractable text found in the PDF.")

    metadata_chunks = []

    for document in documents:
        chunks = chunk_text(document["text"])

        for chunk in chunks:
            metadata_chunks.append({
                "text": chunk,
                "source": pdf_path.name,
                "page": document["page"],
                "chunk_id": len(metadata_chunks)
            })

    if not metadata_chunks:
        raise ValueError("No text chunks were created.")

    embeddings = []
    batch_size = 100

    for i in range(0, len(metadata_chunks), batch_size):

        batch = metadata_chunks[i:i + batch_size]

        texts = [item["text"] for item in batch]

        batch_embeddings = generate_embeddings(texts)

        embeddings.extend(batch_embeddings)

    vectors = np.array(embeddings, dtype="float32")

    # Create cosine similarity index
    index = faiss.IndexFlatIP(vectors.shape[1])

    index.add(vectors)

    index_path = pdf_path.with_suffix(".index")
    metadata_path = pdf_path.with_suffix(".json")

    faiss.write_index(index, str(index_path))

    with metadata_path.open("w", encoding="utf-8") as file:
        json.dump(metadata_chunks, file, ensure_ascii=False, indent=2)

    return {
        "chunks": len(metadata_chunks),
        "vectors": index.ntotal,
        "index_path": str(index_path),
        "metadata_path": str(metadata_path)
    }


if __name__ == "__main__":
    pdf_path = UPLOAD_DIR / "user_7" / "Generative AI & Prompt Engineering.pdf"

    result = build_index(pdf_path)

    print("Upload document index created successfully!")
    print("Chunks:", result["chunks"])
    
    print("Vectors:", result["vectors"])
    print("Index:", result["index_path"])
    print("Metadata:", result["metadata_path"])
