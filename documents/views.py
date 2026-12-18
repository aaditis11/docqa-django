from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from pypdf import PdfReader

from .forms import RegisterForm, DocumentForm
from .models import Document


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

            # Extract text from every page
            try:
                reader = PdfReader(doc.file.path)
                pages = [page.extract_text() or "" for page in reader.pages]
                doc.extracted_text = "\n\n".join(pages)
            except Exception:
                doc.extracted_text = ""
            doc.save()

            return redirect("document_detail", pk=doc.pk)
    else:
        form = DocumentForm()
    return render(request, "documents/upload.html", {"form": form})


@login_required
def document_detail(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    return render(request, "documents/detail.html", {"document": doc})