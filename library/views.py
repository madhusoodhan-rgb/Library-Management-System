from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import Acquisition, Book, Loan, Member, ReferenceRequest


class IssueBookForm(forms.Form):
    member = forms.ModelChoiceField(
        queryset=Member.objects.all().order_by("name"),
        label="Member",
    )
    book = forms.ModelChoiceField(
        queryset=Book.objects.all().order_by("title"),
        label="Book",
    )
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        label="Due date",
    )

    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]

        if due_date < timezone.localdate():
            raise forms.ValidationError(
                "The due date cannot be in the past."
            )

        return due_date


@login_required
def home(request):
    today = timezone.localdate()

    active_loans = Loan.objects.filter(status="issued")
    total_copies = sum(
        Book.objects.values_list("total_copies", flat=True)
    )
    issued_copies = sum(
        active_loans.values_list("book_id", flat=True).count()
        for _ in ()
    )
    issued_copies = active_loans.count()

    context = {
        "member_count": Member.objects.count(),
        "book_count": Book.objects.count(),
        "total_copies": total_copies,
        "issued_copies": issued_copies,
        "available_copies": max(0, total_copies - issued_copies),
        "loan_count": Loan.objects.count(),
        "active_loan_count": active_loans.count(),
        "overdue_loan_count": active_loans.filter(
            due_date__lt=today,
        ).count(),
        "acquisition_count": Acquisition.objects.count(),
        "reference_count": ReferenceRequest.objects.count(),
    }

    return render(request, "library/home.html", context)


@login_required
def circulation(request):
    form = IssueBookForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        book = form.cleaned_data["book"]
        member = form.cleaned_data["member"]
        due_date = form.cleaned_data["due_date"]

        with transaction.atomic():
            # Obtain SQLite's write lock before checking availability.
            Book.objects.filter(pk=book.pk).update(
                total_copies=F("total_copies")
            )
            book.refresh_from_db(fields=["total_copies"])

            active_count = Loan.objects.filter(
                book=book,
                status="issued",
            ).count()

            if active_count >= book.total_copies:
                form.add_error(
                    "book",
                    "No copies are currently available.",
                )
            else:
                Loan.objects.create(
                    book=book,
                    member=member,
                    due_date=due_date,
                    status="issued",
                )

                messages.success(
                    request,
                    f'"{book.title}" issued to {member.name}.',
                )

                return redirect("circulation")

    active_loans = (
        Loan.objects.filter(status="issued")
        .select_related("book", "member")
        .order_by("due_date")
    )

    today = timezone.localdate()
    books = Book.objects.all().order_by("title")
    book_inventory = []

    for book in books:
        issued_count = Loan.objects.filter(
            book=book,
            status="issued",
        ).count()

        book_inventory.append({
            "book": book,
            "issued_count": issued_count,
            "available_count": max(
                0,
                book.total_copies - issued_count,
            ),
        })

    context = {
        "form": form,
        "active_loans": active_loans,
        "today": today,
        "active_count": active_loans.count(),
        "overdue_count": active_loans.filter(
            due_date__lt=today,
        ).count(),
        "available_books": books,
        "members": Member.objects.all().order_by("name"),
        "book_inventory": book_inventory,
    }

    return render(request, "library/circulation.html", context)


@login_required
def return_book(request, loan_id):
    if request.method != "POST":
        return redirect("circulation")

    with transaction.atomic():
        loan = get_object_or_404(
            Loan.objects.select_for_update(),
            pk=loan_id,
        )

        if loan.status == "issued":
            loan.status = "returned"
            loan.return_date = timezone.localdate()

            loan.save(
                update_fields=["status", "return_date"],
            )

            messages.success(
                request,
                f'"{loan.book.title}" has been returned.',
            )
        else:
            messages.info(
                request,
                "This loan was already returned.",
            )

    return redirect("circulation")


@login_required
def returned_loans(request):
    loans = (
        Loan.objects.filter(status="returned")
        .select_related("book", "member")
        .order_by("-return_date")
    )

    return render(
        request,
        "library/returned_loans.html",
        {"loans": loans},
    )


@login_required
def book_search(request):
    query = request.GET.get("q", "").strip()
    books = Book.objects.all().order_by("title")

    if query:
        books = books.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Q(isbn__icontains=query)
            | Q(category__icontains=query)
        )

    books = list(books)
    for book in books:
        book.issued_count = Loan.objects.filter(
            book=book,
            status="issued",
        ).count()
        book.available_count = max(
            0,
            book.total_copies - book.issued_count,
        )

    return render(
        request,
        "library/book_search.html",
        {"books": books, "query": query},
    )


@login_required
def book_live_search(request):
    """
    Return book suggestions as JSON for live search.
    The frontend calls this view while the user types.
    """
    query = request.GET.get("q", "").strip()

    if len(query) < 2:
        return JsonResponse({"results": []})

    books = (
        Book.objects.filter(
            Q(title__icontains=query)
            | Q(author__icontains=query)
            | Q(isbn__icontains=query)
            | Q(category__icontains=query)
        )
        .order_by("title")[:8]
    )

    results = [
        {
            "id": book.id,
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
            "category": book.category,
            "total_copies": book.total_copies,
        }
        for book in books
    ]

    return JsonResponse({"results": results})


@login_required
def member_search(request):
    query = request.GET.get("q", "").strip()
    members = Member.objects.all().order_by("name")

    if query:
        members = members.filter(
            Q(name__icontains=query)
            | Q(member_id__icontains=query)
            | Q(email__icontains=query)
            | Q(member_type__icontains=query)
        )

    return render(
        request,
        "library/member_search.html",
        {"members": members, "query": query},
    )


@login_required
def book_detail(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    issued_count = Loan.objects.filter(
        book=book,
        status="issued",
    ).count()

    available_count = max(
        0,
        book.total_copies - issued_count,
    )

    context = {
        "book": book,
        "issued_count": issued_count,
        "available_count": available_count,
    }

    return render(
        request,
        "library/book_detail.html",
        context,
    )
