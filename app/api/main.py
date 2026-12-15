
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.agent.chatbot import EcommerceChatbot
from app.config import VECTOR_BACKEND
from app.database import (
    init_db,
    get_all_products,
    consume_daily_query,
    get_daily_query_status,
)
from app.schemas import ChatRequest, ChatResponse


app = FastAPI(
    title="E-Commerce AI Recommendation API",
    version="2.0.0",
    description="AI-powered mobile phone shopping assistant.",
)


# --------------------------------------------------
# CORS
# --------------------------------------------------

allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Local product images
# --------------------------------------------------

LOCAL_IMAGE_DIRECTORY = Path(r"F:\scrapper\data\images")

if LOCAL_IMAGE_DIRECTORY.is_dir():
    app.mount(
        "/images",
        StaticFiles(directory=str(LOCAL_IMAGE_DIRECTORY)),
        name="product_images",
    )


# --------------------------------------------------
# Chatbot initialization
# --------------------------------------------------

chatbot = None


@app.on_event("startup")
def startup_event():
    global chatbot

    init_db()
    chatbot = EcommerceChatbot()


# --------------------------------------------------
# Basic endpoints
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "E-Commerce AI Recommendation API",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "vector_backend": VECTOR_BACKEND,
    }


# --------------------------------------------------
# Product catalogue
# --------------------------------------------------

@app.get("/products")
def get_products():

    products = get_all_products()

    return {
        "products": [
            {
                "product_id": product.product_id,
                "brand": product.brand,
                "model": product.model,
                "name": product.name,
                "description": product.description,
                "gtin13": product.gtin13,
                "mpn": product.mpn,
                "price": float(product.price),
                "currency": product.currency,
                "availability": product.availability,
                "ram_gb": product.ram_gb,
                "storage_gb": product.storage_gb,
                "network": product.network,
                "processor": product.processor,
                "color": product.color,
                "image_filename": product.image_filename,
            }
            for product in products
        ]
    }


# --------------------------------------------------
# Daily chatbot usage
# --------------------------------------------------

@app.get("/chat/usage")
def chat_usage(
    user_id: str = Header(
        ...,
        alias="X-User-ID",
        min_length=1,
        max_length=128,
    ),
):

    user_id = user_id.strip()

    if not user_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID.",
        )

    remaining = get_daily_query_status(user_id)

    return {
        "remaining_queries": remaining,
        "daily_limit": 5,
    }


# --------------------------------------------------
# Chat endpoint
# --------------------------------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    user_id: str = Header(
        ...,
        alias="X-User-ID",
        min_length=1,
        max_length=128,
    ),
):

    if chatbot is None:
        raise HTTPException(
            status_code=503,
            detail="Chatbot is not initialized.",
        )

    user_id = user_id.strip()

    if not user_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID.",
        )

    # Production Neon retrieval requires a browser-generated vector.
    if VECTOR_BACKEND == "neon" and request.query_embedding is None:
        raise HTTPException(
            status_code=422,
            detail="A 384-dimensional query embedding is required.",
        )

    # Consume the daily query allowance.
    remaining_queries = consume_daily_query(user_id)

    if remaining_queries is None:
        raise HTTPException(
            status_code=429,
            detail={
                "message": (
                    "You've reached your daily limit of "
                    "5 AI queries. Please try again tomorrow."
                ),
                "remaining_queries": 0,
            },
        )

    try:

        response, recommendations, comparison = chatbot.chat(
            message=request.message,
            query_embedding=request.query_embedding,
        )

        return ChatResponse(
            answer=response,
            recommendations=recommendations,
            comparison=comparison,
            remaining_queries=remaining_queries,
        )

    except Exception as exc:

        print(f"Chat processing error: {exc}")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your request.",
        ) from exc
