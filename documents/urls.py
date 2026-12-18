from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.document_list, name="document_list"),
    path("upload/", views.upload_document, name="upload_document"),
    path("document/<int:pk>/", views.document_detail, name="document_detail"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]