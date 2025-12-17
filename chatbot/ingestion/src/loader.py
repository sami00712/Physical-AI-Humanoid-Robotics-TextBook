import argparse
import uuid
import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
import asyncpg

load_dotenv()  # .env file load karega

class Settings(BaseSettings):
    neon_database_url: str

settings = Settings()

async def register_book(title: str, author: str, input_file: str) -> str:
    book_id = str(uuid.uuid4())
    
    # Book text load karo (sirf metadata ke liye size ya confirmation)
    try:
        with open(input_file, "r", encoding="utf-8") as f:
            text_preview = f.read(500)  # pehle 500 chars
        print(f"Book content loaded successfully from: {input_file}")
        print(f"Preview: {text_preview[:200]}...\n")
    except Exception as e:
        print(f"Warning: Could not read input file: {e}")
    
    conn = await asyncpg.connect(settings.neon_database_url)
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS books (id TEXT PRIMARY KEY, title TEXT, author TEXT, source_file TEXT)"
    )
    await conn.execute(
        "INSERT INTO books (id, title, author, source_file) VALUES ($1, $2, $3, $4)",
        book_id, title, author, os.path.basename(input_file)
    )
    await conn.close()
    return book_id

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Register a book in the database")
    parser.add_argument("--book-title", required=True, help="Title of the book")
    parser.add_argument("--author", default="Unknown", help="Author name")
    parser.add_argument("--input-file", default="../full_book_for_rag.txt", help="Path to the book text file")
    
    args = parser.parse_args()

    import asyncio
    book_id = asyncio.run(register_book(args.book_title, args.author, args.input_file))
    
    print(f"\nBook registered successfully!")
    print(f"Generated book_id: {book_id}")
    print(f"\nAb next commands mein yeh book_id use karo:")
    print(f"python -m src.chunker --book-id {book_id}")
    print(f"python -m src.uploader --book-id {book_id}\n")