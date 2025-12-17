import argparse
import asyncio
import asyncpg
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    neon_database_url: str

settings = Settings()

CHUNK_SIZE = 1000  # characters (~200-250 words)
OVERLAP = 200

async def chunk_book(book_id: str, text: str):
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - OVERLAP  # overlap for better context
    
    conn = await asyncpg.connect(settings.neon_database_url)
    await conn.execute(
        """CREATE TABLE IF NOT EXISTS chunks (
            id SERIAL PRIMARY KEY, 
            book_id TEXT, 
            chunk_text TEXT, 
            chunk_index INT
        )"""
    )
    for i, chunk in enumerate(chunks):
        await conn.execute(
            "INSERT INTO chunks (book_id, chunk_text, chunk_index) VALUES ($1, $2, $3)",
            book_id, chunk, i
        )
    await conn.close()
    print(f"Chunking complete! Created {len(chunks)} chunks for book_id: {book_id}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chunk the book text")
    parser.add_argument("--book-id", required=True, help="Book ID from loader")
    parser.add_argument("--input-file", default="../full_book_for_rag.txt", help="Path to the full book text file")
    
    args = parser.parse_args()

    print(f"Loading book text from: {args.input_file}")
    try:
        with open(args.input_file, "r", encoding="utf-8") as f:
            text = f.read()
        print(f"Loaded {len(text):,} characters successfully.\n")
    except FileNotFoundError:
        print(f"Error: File not found: {args.input_file}")
        print("Check karo ke file project root mein hai aur naam sahi hai.")
        exit(1)

    asyncio.run(chunk_book(args.book_id, text))