import argparse
import asyncio
import asyncpg
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams
from cohere import Client
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
import os

load_dotenv()

class Settings(BaseSettings):
    cohere_api_key: str
    qdrant_url: str
    qdrant_api_key: str

settings = Settings()

cohere_client = Client(settings.cohere_api_key)
qdrant_client = QdrantClient(url=settings.qdrant_url, api_key=settings.qdrant_api_key)

COLLECTION_NAME = "book_vectors"

async def upload_chunks(book_id: str):
    conn = await asyncpg.connect(os.getenv("NEON_DATABASE_URL"))
    rows = await conn.fetch("SELECT chunk_index, chunk_text FROM chunks WHERE book_id = $1 ORDER BY chunk_index", book_id)
    await conn.close()

    texts = [row["chunk_text"] for row in rows]
    if not texts:
        print("No chunks found!")
        return

    # Embeddings generate
    response = cohere_client.embed(
        texts=texts,
        model="embed-english-v3.0",
        input_type="search_document"
    )
    vectors = response.embeddings

    # Collection create if not exists
    collections = qdrant_client.get_collections()
    if COLLECTION_NAME not in [c.name for c in collections.collections]:
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE)
        )

    # Upload with text in payload
    points = []
    for i, vector in enumerate(vectors):
        points.append({
            "id": i,
            "vector": vector,
            "payload": {
                "book_id": book_id,
                "chunk_index": i,
                "chunk_text": texts[i]  # یہاں اصل متن ڈال رہے ہیں
            }
        })

    qdrant_client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Uploaded {len(vectors)} vectors to Qdrant successfully with text in payload!")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--book-id", required=True)
    args = parser.parse_args()

    asyncio.run(upload_chunks(args.book_id))