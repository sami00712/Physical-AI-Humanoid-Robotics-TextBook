from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from qdrant_client import QdrantClient
from cohere import Client
from dotenv import load_dotenv
import os

load_dotenv()

# Config
COHERE_API_KEY = os.getenv("COHERE_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

if not all([COHERE_API_KEY, QDRANT_URL, QDRANT_API_KEY]):
    raise ValueError("Missing required environment variables in .env file")

cohere_client = Client(COHERE_API_KEY)
qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

COLLECTION_NAME = "book_vectors"
TOP_K = 5

app = FastAPI(title="Physical AI Book RAG Chatbot")

# Add CORS to allow chat.html to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins (good for local testing)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    book_id: str

@app.get("/health")
async def health_check():
    return {"status": "OK", "message": "Chatbot is running!"}

@app.post("/query")
async def general_query(request: QueryRequest):
    try:
        # Embed query
        query_embedding = cohere_client.embed(
            texts=[request.query],
            model="embed-english-v3.0",
            input_type="search_query"
        ).embeddings[0]

        # Search
        search_result = qdrant_client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_embedding,
            limit=TOP_K,
            with_payload=True
        )

        # Flexible context extraction
        context_chunks = []
        for hit in search_result:
            if hit.payload:
                text = (
                    hit.payload.get("chunk_text") or
                    hit.payload.get("text") or
                    hit.payload.get("content") or
                    hit.payload.get("page_content") or
                    str(hit.payload)
                )
                if text and isinstance(text, str) and len(text.strip()) > 30:
                    context_chunks.append(text.strip())

        context = "\n\n".join(context_chunks)

        if not context.strip():
            return {"answer": "Sorry, no relevant text found in the book for this question."}

        # Generate answer
        prompt = f"""Use ONLY this book context to answer. 
If not in context, say "I don't know".

Context:
{context}

Question: {request.query}
Answer:"""

        response = cohere_client.chat(
            message=prompt,
            model="command-a-03-2025",
            temperature=0.3
        )

        return {"answer": response.text}

    except Exception as e:
        return {"answer": f"Error: {str(e)}"}
@app.get("/")
async def root():
    return {"message": "RAG Chatbot is live! Visit /docs for testing."}




# from fastapi import FastAPI
# from pydantic import BaseModel
# from qdrant_client import QdrantClient
# from cohere import Client
# from dotenv import load_dotenv
# import os
# from fastapi.middleware.cors import CORSMiddleware

# load_dotenv()

# # Config
# COHERE_API_KEY = os.getenv("COHERE_API_KEY")
# QDRANT_URL = os.getenv("QDRANT_URL")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# if not all([COHERE_API_KEY, QDRANT_URL, QDRANT_API_KEY]):
#     raise ValueError("Missing required environment variables in .env file")

# cohere_client = Client(COHERE_API_KEY)
# qdrant_client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)

# COLLECTION_NAME = "book_vectors"
# TOP_K = 5

# app = FastAPI(title="Physical AI Book RAG Chatbot")

# class QueryRequest(BaseModel):
#     query: str
#     book_id: str

# @app.get("/health")
# async def health_check():
#     return {"status": "OK", "message": "Chatbot is running!"}

# @app.post("/query")
# async def general_query(request: QueryRequest):
#     try:
#         # Embed the query
#         query_embedding = cohere_client.embed(
#             texts=[request.query],
#             model="embed-english-v3.0",
#             input_type="search_query"
#         ).embeddings[0]

#         # Search in Qdrant
#         search_result = qdrant_client.search(
#             collection_name=COLLECTION_NAME,
#             query_vector=query_embedding,
#             limit=TOP_K,
#             with_payload=True
#         )

#         # Extract context
#         context_chunks = []
#         for hit in search_result:
#             if hit.payload and "chunk_text" in hit.payload:
#                 context_chunks.append(hit.payload["chunk_text"])

#         context = "\n\n".join(context_chunks)

#         if not context.strip():
#             return {"answer": "I couldn't find relevant content in the book for this question."}

#         # Generate answer
#         prompt = f"""Based only on the following book content, answer the question.
# If the answer is not in the context, say "I don't know."

# Context:
# {context}

# Question: {request.query}
# Answer:"""

#         response = cohere_client.chat(
#             message=prompt,
#             model="command-r-plus",
#             temperature=0.3
#         )

#         return {"answer": response.text}

#     except Exception as e:
#         return {"answer": f"Error: {str(e)}"}

# @app.get("/")
# async def root():
#     return {"message": "RAG Chatbot is live! Visit /docs for testing."} 

# from fastapi import FastAPI
# from pydantic import BaseModel
# from qdrant_client import QdrantClient
# from cohere import Client
# from dotenv import load_dotenv
# import os

# # Load env
# load_dotenv()

# COHERE_API_KEY = os.getenv("COHERE_API_KEY")
# QDRANT_URL = os.getenv("QDRANT_URL")
# QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

# if not COHERE_API_KEY or not QDRANT_URL or not QDRANT_API_KEY:
#     raise RuntimeError("❌ Missing environment variables")

# # Clients
# cohere_client = Client(COHERE_API_KEY)
# qdrant_client = QdrantClient(
#     url=QDRANT_URL,
#     api_key=QDRANT_API_KEY,
# )

# COLLECTION_NAME = "book_vectors"
# TOP_K = 5

# app = FastAPI(title="RAG Book Chatbot")

# class QueryRequest(BaseModel):
#     query: str

# @app.get("/")
# def root():
#     return {"message": "✅ RAG Chatbot running"}

# @app.post("/query")
# def query_book(request: QueryRequest):
#     try:
#         # 1️⃣ Embed query
#         embed = cohere_client.embed(
#             texts=[request.query],
#             model="embed-english-v3.0",
#             input_type="search_query"
#         ).embeddings[0]

#         # 2️⃣ Qdrant search (NEW SDK)
#         results = qdrant_client.query_points(
#             collection_name=COLLECTION_NAME,
#             query=embed,
#             limit=TOP_K,
#             with_payload=True
#         ).points

#         # 3️⃣ Collect context
#         contexts = []
#         for p in results:
#             if p.payload and "text" in p.payload:
#                 contexts.append(p.payload["text"])

#         if not contexts:
#             return {"answer": "I don't know. The book does not contain this information."}

#         context = "\n\n".join(contexts)

#         # 4️⃣ Ask Cohere
#         prompt = f"""
# Answer ONLY from the context.
# If answer not found, say "I don't know".

# Context:
# {context}

# Question: {request.query}
# Answer:
# """

#         response = cohere_client.chat(
#             model="command-r-plus",
#             message=prompt,
#             temperature=0.3
#         )

#         return {"answer": response.text}

#     except Exception as e:
#         return {"error": str(e)}
