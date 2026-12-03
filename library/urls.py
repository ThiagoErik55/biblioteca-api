from django.urls import path
from . import views

urlpatterns = [
    path("books", views.book_list),
    path("books/available", views.book_available),
    path("books/<int:id>", views.book_detail),
    path("loans", views.loan_list),
    path("loans/<int:id>", views.loan_detail),
]