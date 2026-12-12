# SmartReco AI

Production-ready behavioral recommendation platform scaffold.

## Getting Started

1. Copy `.env.example` to `.env` and update values.
2. Install dependencies with Poetry:
   ```bash
   poetry install
   ```
3. Run the app:
   ```bash
   poetry run uvicorn app.main:app --reload
   ```

## Features

- FastAPI backend
- SQLAlchemy async models
- JWT auth scaffold
- Product, recommendation, and event models
- Chroma vector retrieval and OpenAI recommendation generation
