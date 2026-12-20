from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from pypdf import PdfReader

from .forms import RegisterForm, DocumentForm
from .models import Document, Chunk
from .chunking import split_text
from .embeddings import embed_texts
from .search import search_chunks
from .llm import answer_question


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("document_list")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})


@login_required
def document_list(request):
    docs = Document.objects.filter(owner=request.user).order_by("-uploaded_at")
    return render(request, "documents/list.html", {"documents": docs})


@login_required
def upload_document(request):
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save(commit=False)
            doc.owner = request.user
            doc.save()

            try:
                reader = PdfReader(doc.file.path)
                pages = [page.extract_text() or "" for page in reader.pages]
            except Exception:
                pages = []

            doc.extracted_text = "\n\n".join(pages)
            doc.save()

            pieces = []
            for page_number, page_text in enumerate(pages, start=1):
                for piece in split_text(page_text):
                    pieces.append((page_number, piece))

            if pieces:
                vectors = embed_texts([p[1] for p in pieces])
                for index, ((page_number, piece), vec) in enumerate(zip(pieces, vectors)):
                    Chunk.objects.create(
                        document=doc,
                        page_number=page_number,
                        chunk_index=index,
                        text=piece,
                        embedding=vec,
                    )

            return redirect("document_detail", pk=doc.pk)
    else:
        form = DocumentForm()
    return render(request, "documents/upload.html", {"form": form})


@login_required
def document_detail(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    return render(request, "documents/detail.html", {"document": doc})


@login_required
def search(request):
    question = request.GET.get("q", "").strip()
    results = []
    if question:
        results = search_chunks(request.user, question)
    return render(request, "documents/search.html", {"question": question, "results": results})


@login_required
def ask(request):
    question = request.GET.get("q", "").strip()
    answer = None
    sources = []
    error = None
    if question:
        results = search_chunks(request.user, question, top_k=4)
        sources = [chunk for chunk, score in results]
        if not sources:
            error = "No documents found. Upload a PDF first."
        else:
            try:
                answer = answer_question(question, sources)
            except Exception as e:
                error = f"The AI request failed: {e}"
    return render(request, "documents/ask.html", {
        "question": question,
        "answer": answer,
        "sources": sources,
        "error": error,
    })