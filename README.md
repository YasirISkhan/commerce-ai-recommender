# 🛍️ CommerceAI — Smarter Shopping, Powered by AI

**An AI-powered e-commerce platform that makes product discovery conversational, intelligent, and personalized.**

<p align="center">
  <a href="https://commerceai-lake.vercel.app/">
    <strong>🚀 Live Demo</strong>
  </a>
  &nbsp; | &nbsp;
  <a href="https://github.com/YasirISkhan/commerce-ai-recommender">
    <strong>💻 Source Code</strong>
  </a>
</p>

---

## 🌟 Overview

Traditional e-commerce platforms rely heavily on keyword-based searches, requiring customers to know exactly what they are looking for. Finding the right product often involves multiple searches, filters, and manual comparisons.

**CommerceAI reimagines this experience using Artificial Intelligence.**

Instead of navigating through countless filters, users can simply describe what they need in natural language.

For example:

> "I need a smartphone with at least 8GB RAM, good performance, and a budget under 2,000 SAR."

CommerceAI understands the request, identifies relevant product attributes, searches the catalog using semantic retrieval and structured constraints, and presents relevant recommendations through an intelligent conversational assistant.

The initial implementation focuses on smartphone discovery, with an architecture designed to support broader product catalogs.

## ✨ Key AI Features

| Feature | Description |
|---|---|
| 🤖 Conversational Shopping | LLM-powered assistant for natural-language product discovery. |
| 🔍 Semantic Product Search | Vector-based retrieval that understands meaning and customer intent beyond exact keywords. |
| 🎯 Personalized Recommendations | Context-aware product suggestions based on user requirements. |
| 🧠 Intelligent Query Understanding | Extracts product attributes, budget constraints, and comparison criteria. |
| ⚖️ AI-Driven Comparisons | Compares products and generates contextual insights to support purchasing decisions. |

## 🏗️ System Architecture

CommerceAI combines Large Language Models, semantic retrieval, structured product data, and a modern web application.

**How it works:**

1. **User Query:** The customer describes their product requirements in natural language.
2. **Query Understanding:** The AI interprets the request and extracts relevant product constraints.
3. **Hybrid Retrieval:** Semantic vector search and structured database filtering identify relevant products.
4. **AI Reasoning:** The LLM processes retrieved product information and generates contextual recommendations.
5. **Presentation:** Relevant products, comparisons, and explanations are presented through the conversational interface.

### Architecture Flow

```mermaid
flowchart TD
    A[Customer Query] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[LLM-powered AI Agent]
    D --> E[Query Understanding]
    E --> F[Hybrid Product Retrieval]
    F --> G[Neon PostgreSQL + pgvector]
    G --> H[Relevant Products]
    H --> I[LLM Recommendation Generation]
    I --> J[Product Cards & AI Response]
```

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript |
| Backend | Python, FastAPI |
| LLM Integration | Groq, LangChain |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Vector Search | PostgreSQL, pgvector |
| Database | Neon PostgreSQL |
| Deployment | Vercel, Render |
| Version Control | Git, GitHub |

## ☁️ Deployment

CommerceAI is deployed using cloud hosting services:

- **Frontend:** Vercel
- **Backend:** Render
- **Database & Vector Storage:** Neon PostgreSQL

🔗 **Live Application:** https://commerceai-lake.vercel.app/

## 🚀 Run Locally

### Prerequisites

- Python 3.12+
- Node.js and npm
- Groq API key
- Neon PostgreSQL database with pgvector enabled

### 1. Clone the repository

```bash
git clone https://github.com/YasirISkhan/commerce-ai-recommender.git
cd commerce-ai-recommender
```

### 2. Configure the backend

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install backend dependencies:

```bash
pip install -r requirements.render.txt
```

Configure your environment variables in a `.env` file using the project's configuration requirements:

```env
GROQ_API_KEY=your_groq_api_key
NEON_DATABASE_URL=your_neon_database_url
```

Start the backend:

```bash
uvicorn app.api.main:app --reload
```

Backend API documentation:

`http://localhost:8000/docs`

### 3. Configure the frontend

Open another terminal:

```bash
cd frontend/react-app
npm install
npm run dev
```

Open the local URL provided by Vite.

**Note:** The application requires valid backend and database credentials to retrieve products and process AI queries.

## 📁 Project Structure

```text
commerce-ai-recommender/
│
├── app/
│   ├── agent/          # AI agent and conversational logic
│   ├── api/            # FastAPI endpoints
│   ├── retrieval/      # Embeddings and product retrieval
│   ├── tools/          # Product search and detail tools
│   ├── ingestion/      # Product data processing
│   ├── database.py     # Database operations
│   └── schemas.py      # Application data models
│
├── frontend/
│   └── react-app/      # React application
│
├── tests/              # Application tests
├── requirements.txt
└── README.md
```

## 🔮 Future Scope

CommerceAI is designed to evolve beyond conventional product search. Potential enhancements include:

- Multimodal product discovery using text and images.
- Long-term conversational context and user preference learning.
- Advanced recommendation and ranking algorithms.
- Personalized shopping experiences across multiple product categories.

## 👨‍💻 Author

**Yasir Khan**

Computer Science | AI Engineering | LLM Applications | Intelligent Systems

- GitHub: [YasirISkhan](https://github.com/YasirISkhan)
- Project Repository: [CommerceAI](https://github.com/YasirISkhan/commerce-ai-recommender)

---

⭐ If you find CommerceAI interesting, consider giving the repository a star!

**CommerceAI — Turning product search into intelligent conversations.**
