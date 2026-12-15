# 🛍️ E-Commerce AI Recommendation Agent

A runnable reference implementation of an AI-powered e-commerce shopping
assistant using:

- Python
- LangChain
- LLM tool calling
- Sentence Transformers
- ChromaDB
- SQLite + SQLAlchemy
- FastAPI
- Streamlit

The application combines semantic product search with structured product
constraints such as category, brand, price, rating, and availability.

## Architecture

```text
User
  │
  ▼
Streamlit
  │
  ▼
FastAPI
  │
  ▼
LangChain Chatbot
  │
  ├───────────────┐
  ▼               ▼
search_products   get_product_details
  │
  ▼
Product Search Engine
  │
  ├───────────────┐
  ▼               ▼
SQLite          ChromaDB
structured      semantic
filters         retrieval
  │               │
  └───────┬───────┘
          ▼
      Ranked Products
          │
          ▼
      LLM Response
          │
          ▼
   Product Recommendation Cards
```

## Project structure

```text
ecommerce-ai-recommender/
├── app/
│   ├── agent/
│   │   ├── chatbot.py
│   │   └── prompts.py
│   ├── api/
│   │   └── main.py
│   ├── ingestion/
│   │   └── ingest_products.py
│   ├── retrieval/
│   │   ├── embeddings.py
│   │   ├── product_search.py
│   │   └── vector_store.py
│   ├── tools/
│   │   ├── product_tools.py
│   │   └── tool_registry.py
│   ├── config.py
│   ├── database.py
│   └── schemas.py
├── data/
│   └── products.csv
├── frontend/
│   └── streamlit_app.py
├── tests/
│   └── test_search.py
├── .env.example
├── .gitignore
└── requirements.txt
```

## 1. Create a virtual environment

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Windows CMD

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### Linux/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

## 3. Configure your API key

Copy `.env.example` to `.env`.

### Windows

```powershell
copy .env.example .env
```

### Linux/macOS

```bash
cp .env.example .env
```

Then edit `.env`:

```text
OPENAI_API_KEY=your_real_key
```

You can also change `LLM_MODEL` if your account has access to another
OpenAI chat model.

## 4. Ingest the product catalog

Run this from the project root:

```bash
python -m app.ingestion.ingest_products
```

This creates:

```text
products.db
vectorstore/
```

The CSV is loaded into SQLite and embedded into ChromaDB.

## 5. Test retrieval

Run:

```bash
python -m pytest tests/test_search.py -q
```

If `pytest` is not installed:

```bash
pip install pytest
```

You can also test the search manually:

```bash
python -c "from app.retrieval.product_search import ProductSearchEngine; print(ProductSearchEngine().search('wireless headphones for travel', max_price=1500, min_rating=4.5))"
```

## 6. Start the FastAPI backend

Open a terminal in the project root:

```bash
uvicorn app.api.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## 7. Start the Streamlit frontend

Open a second terminal, activate the same virtual environment, and run:

```bash
streamlit run frontend/streamlit_app.py
```

Open the URL shown by Streamlit, normally:

```text
http://localhost:8501
```

## Example queries

Try:

```text
I need wireless headphones under 1500 SAR for travel.
```

```text
Recommend a laptop under 5000 SAR for programming.
```

```text
Show me Apple laptops with a rating above 4.5.
```

```text
I need something lightweight for studying.
```

## Important notes

1. The sample dataset is intentionally small. Replace `data/products.csv`
   with your own catalog when you are ready.
2. After changing the CSV, run the ingestion command again.
3. The first embedding-model load can take some time because the
   Sentence Transformers model is downloaded and cached locally.
4. The chatbot requires a valid `OPENAI_API_KEY`.
5. SQLite and ChromaDB are local development stores in this version.

## What this package implements

This package covers the first implementation phase:

1. Project setup
2. Product dataset
3. Configuration
4. Embedding model
5. Chroma vector store
6. Product document creation
7. Product ingestion
8. Semantic retrieval
9. Retrieval testing
10. LangChain product tools
11. LLM chatbot
12. Conversation history
13. Streamlit interface
14. Product recommendation schema
15. SQLite structured product database
16. Hybrid structured + semantic retrieval
17. FastAPI backend
18. Streamlit → FastAPI integration
19. Product recommendation cards

It intentionally does not implement later production features such as
authentication, Redis, PostgreSQL, Docker, CI/CD, advanced evaluation,
or deployment.
