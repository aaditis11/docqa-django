# DocQA

A Django app where users register, log in, upload PDFs and view the extracted text.

## Features
- User registration and login
- PDF upload with text extraction (pypdf)
- Per-user document list, so users only see their own files

## Setup
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py runserver

## Roadmap
- Stage 2: text chunking, embeddings and semantic search
- Stage 3: LLM answers with citations
- Stage 4: Celery, Docker, CI and deployment