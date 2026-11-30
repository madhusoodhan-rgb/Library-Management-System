from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Book, Loan, Member


class CirculationAvailabilityTests(TestCase):
    def setUp(self):
        User = get_user_model()
        user = User.objects.create_user(
            username="testlibrarian",
            password="test-password-123",
        )
        self.client.force_login(user)

        self.member = Member.objects.create(
            member_id="TEST001",
            name="Test Member",
            email="testmember@example.com",
        )
        self.book = Book.objects.create(
            title="Test Book",
            isbn="TEST-ISBN-001",
            author="Test Author",
            category="Testing",
            total_copies=1,
        )

    def test_available_book_can_be_issued(self):
        due_date = (
            timezone.localdate() + timedelta(days=7)
        ).isoformat()

        response = self.client.post(
            reverse("circulation"),
            {
                "member": self.member.pk,
                "book": self.book.pk,
                "due_date": due_date,
            },
        )

        self.assertRedirects(response, reverse("circulation"))
        self.assertEqual(
            Loan.objects.filter(
                book=self.book,
                status="issued",
            ).count(),
            1,
        )

    def test_fully_issued_book_is_rejected(self):
        Loan.objects.create(
            book=self.book,
            member=self.member,
            due_date=timezone.localdate() + timedelta(days=7),
            status="issued",
        )

        due_date = (
            timezone.localdate() + timedelta(days=7)
        ).isoformat()

        response = self.client.post(
            reverse("circulation"),
            {
                "member": self.member.pk,
                "book": self.book.pk,
                "due_date": due_date,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            Loan.objects.filter(
                book=self.book,
                status="issued",
            ).count(),
            1,
        )
        self.assertContains(
            response,
            "No copies are currently available.",
        )

    def test_returning_book_restores_availability(self):
        loan = Loan.objects.create(
            book=self.book,
            member=self.member,
            due_date=timezone.localdate() + timedelta(days=7),
            status="issued",
        )

        response = self.client.post(
            reverse("return_book", args=[loan.pk])
        )

        self.assertRedirects(response, reverse("circulation"))

        loan.refresh_from_db()
        self.assertEqual(loan.status, "returned")
        self.assertIsNotNone(loan.return_date)

        response = self.client.post(
            reverse("circulation"),
            {
                "member": self.member.pk,
                "book": self.book.pk,
                "due_date": (
                    timezone.localdate() + timedelta(days=7)
                ).isoformat(),
            },
        )

        self.assertRedirects(response, reverse("circulation"))
        self.assertEqual(
            Loan.objects.filter(
                book=self.book,
                status="issued",
            ).count(),
            1,
        )

    def test_past_due_date_is_rejected(self):
        past_due_date = (
            timezone.localdate() - timedelta(days=1)
        ).isoformat()

        response = self.client.post(
            reverse("circulation"),
            {
                "member": self.member.pk,
                "book": self.book.pk,
                "due_date": past_due_date,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Loan.objects.count(), 0)

    def test_duplicate_return_does_not_change_return_date(self):
        loan = Loan.objects.create(
            book=self.book,
            member=self.member,
            due_date=timezone.localdate() + timedelta(days=7),
            status="issued",
        )

        url = reverse("return_book", args=[loan.pk])

        self.client.post(url)
        loan.refresh_from_db()
        original_return_date = loan.return_date

        self.client.post(url)
        loan.refresh_from_db()

        self.assertEqual(loan.status, "returned")
        self.assertEqual(loan.return_date, original_return_date)

    def test_circulation_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("circulation"))

        self.assertEqual(response.status_code, 302)

    def test_duplicate_return_does_not_change_return_date(self):
        loan = Loan.objects.create(
            book=self.book,
            member=self.member,
            due_date=timezone.localdate() + timedelta(days=7),
            status="issued",
        )

        url = reverse("return_book", args=[loan.pk])

        self.client.post(url)
        loan.refresh_from_db()
        original_return_date = loan.return_date

        self.client.post(url)
        loan.refresh_from_db()

        self.assertEqual(loan.status, "returned")
        self.assertEqual(loan.return_date, original_return_date)

    def test_circulation_requires_login(self):
        self.client.logout()

        response = self.client.get(reverse("circulation"))

        self.assertEqual(response.status_code, 302)
