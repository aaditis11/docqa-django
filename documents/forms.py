from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Document


class RegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email")


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ("title", "file")

    def clean_file(self):
        f = self.cleaned_data["file"]
        if not f.name.lower().endswith(".pdf"):
            raise forms.ValidationError("Please upload a PDF file.")
        return f