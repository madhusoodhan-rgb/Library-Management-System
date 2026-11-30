from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("circulation/", views.circulation, name="circulation"),
    path("circulation/return/<int:loan_id>/", views.return_book, name="return_book"),
    path("returned-loans/", views.returned_loans, name="returned_loans"),
    path("books/search/", views.book_search, name="book_search"),
    path("members/search/", views.member_search, name="member_search"),
    path("books/<int:book_id>/", views.book_detail, name="book_detail"),
    path("books/live-search/", views.book_live_search, name="book_live_search"),
]
