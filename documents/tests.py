from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .chunking import split_text
from .forms import DocumentForm
from .models import Document, Chunk


class ChunkingTests(TestCase):
    def test_short_text_gives_one_chunk(self):
        self.assertEqual(split_text("hello world"), ["hello world"])

    def test_long_text_is_split_with_overlap(self):
        text = "word " * 500
        chunks = split_text(text, size=200, overlap=50)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= 200 for c in chunks))

    def test_empty_text_gives_no_chunks(self):
        self.assertEqual(split_text(""), [])


class FormTests(TestCase):
    def test_rejects_non_pdf(self):
        f = SimpleUploadedFile("notes.txt", b"hello")
        form = DocumentForm(data={"title": "Notes"}, files={"file": f})
        self.assertFalse(form.is_valid())

    def test_accepts_pdf_name(self):
        f = SimpleUploadedFile("notes.pdf", b"%PDF-1.4 fake")
        form = DocumentForm(data={"title": "Notes"}, files={"file": f})
        self.assertTrue(form.is_valid())


class AccessTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pass12345!")
        self.bob = User.objects.create_user("bob", password="pass12345!")
        self.doc = Document.objects.create(
            owner=self.alice, title="Alice doc", file="pdfs/x.pdf", extracted_text="secret"
        )

    def test_login_required_for_list(self):
        response = self.client.get(reverse("document_list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response.url)

    def test_owner_can_view_document(self):
        self.client.login(username="alice", password="pass12345!")
        response = self.client.get(reverse("document_detail", args=[self.doc.pk]))
        self.assertEqual(response.status_code, 200)

    def test_other_user_cannot_view_document(self):
        self.client.login(username="bob", password="pass12345!")
        response = self.client.get(reverse("document_detail", args=[self.doc.pk]))
        self.assertEqual(response.status_code, 404)

    def test_list_only_shows_own_documents(self):
        self.client.login(username="bob", password="pass12345!")
        response = self.client.get(reverse("document_list"))
        self.assertNotContains(response, "Alice doc")


class SearchTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user("alice", password="pass12345!")
        self.bob = User.objects.create_user("bob", password="pass12345!")
        doc = Document.objects.create(owner=self.alice, title="Alice doc", file="pdfs/x.pdf")
        Chunk.objects.create(
            document=doc, page_number=1, chunk_index=0, text="flutter app", embedding=[1.0, 0.0]
        )

    @patch("documents.search.embed_query", return_value=[1.0, 0.0])
    def test_search_finds_own_chunks(self, _mock):
        from .search import search_chunks
        results = search_chunks(self.alice, "flutter")
        self.assertEqual(len(results), 1)

    @patch("documents.search.embed_query", return_value=[1.0, 0.0])
    def test_search_never_returns_other_users_chunks(self, _mock):
        from .search import search_chunks
        results = search_chunks(self.bob, "flutter")
        self.assertEqual(results, [])