from django import forms
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from .models import Member, Book, Loan, Acquisition, ReferenceRequest


@admin.register(Member)
class MemberAdmin(admin.ModelAdmin):
    list_display = ("member_id", "name", "email", "member_type")
    search_fields = ("member_id", "name", "email")
    list_filter = ("member_type",)


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "isbn", "author", "category", "total_copies")
    search_fields = ("title", "isbn", "author")
    list_filter = ("category",)


class LoanForm(forms.ModelForm):
    class Meta:
        model = Loan
        fields = "__all__"

    def clean(self):
        cleaned = super().clean()
        book = cleaned.get("book")
        due_date = cleaned.get("due_date")
        status = cleaned.get("status")

        if due_date and due_date < timezone.localdate():
            self.add_error("due_date", "The due date cannot be in the past.")

        if book and status == "issued":
            active_loans = Loan.objects.filter(
                book=book,
                status="issued",
            )

            if self.instance.pk:
                active_loans = active_loans.exclude(pk=self.instance.pk)

            if active_loans.count() >= book.total_copies:
                self.add_error(
                    "book",
                    "No copies are available to issue for this book.",
                )

        return cleaned


@admin.action(description="Mark selected loans as returned")
def mark_as_returned(modeladmin, request, queryset):
    queryset.filter(status="issued").update(
        status="returned",
        return_date=timezone.localdate(),
    )


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    form = LoanForm
    list_display = (
        "book", "member", "issue_date", "due_date",
        "return_date", "status",
    )
    list_filter = ("status", "issue_date", "due_date")
    search_fields = (
        "book__title", "member__name", "member__member_id",
    )
    date_hierarchy = "issue_date"
    actions = [mark_as_returned]


@admin.register(Acquisition)
class AcquisitionAdmin(admin.ModelAdmin):
    list_display = ("title", "supplier", "quantity", "request_date", "received")
    list_filter = ("received", "request_date")
    search_fields = ("title", "supplier")


@admin.register(ReferenceRequest)
class ReferenceRequestAdmin(admin.ModelAdmin):
    list_display = ("subject", "member", "request_date", "resolved")
    list_filter = ("resolved", "request_date")
    search_fields = ("subject", "member__name", "description")
