
from django.db import models


class Member(models.Model):
    MEMBER_TYPES = [
        ("student", "Student"),
        ("faculty", "Faculty"),
        ("staff", "Staff"),
    ]

    member_id = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    member_type = models.CharField(
        max_length=20,
        choices=MEMBER_TYPES,
        default="student",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.member_id} - {self.name}"


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    author = models.CharField(max_length=150)
    publisher = models.CharField(max_length=150, blank=True)
    category = models.CharField(max_length=100)
    total_copies = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title} - {self.isbn}"


class Loan(models.Model):
    STATUS_CHOICES = [
        ("issued", "Issued"),
        ("returned", "Returned"),
    ]

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name="loans",
    )
    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="loans",
    )
    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()
    return_date = models.DateField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="issued",
    )

    def __str__(self):
        return f"{self.book.title} - {self.member.name}"


class Acquisition(models.Model):
    title = models.CharField(max_length=200)
    supplier = models.CharField(max_length=150)
    quantity = models.PositiveIntegerField(default=1)
    request_date = models.DateField(auto_now_add=True)
    received = models.BooleanField(default=False)

    def __str__(self):
        return self.title


class ReferenceRequest(models.Model):
    member = models.ForeignKey(
        Member,
        on_delete=models.PROTECT,
        related_name="reference_requests",
    )
    subject = models.CharField(max_length=200)
    description = models.TextField()
    request_date = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    def __str__(self):
        return self.subject
