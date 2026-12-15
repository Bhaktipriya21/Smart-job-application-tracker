from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import JobApplication, UserProfile


class JobTrackerViewsTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="sam",
            password="test-pass-12345",
        )
        self.other_user = get_user_model().objects.create_user(
            username="alex",
            password="test-pass-12345",
        )
        self.application = JobApplication.objects.create(
            user=self.user,
            company="Northstar",
            role="Python Developer",
            date_applied=date(2025, 1, 15),
            status=JobApplication.Status.INTERVIEW,
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_dashboard_shows_user_application_statistics(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_applications"], 1)
        self.assertEqual(response.context["interview_count"], 1)

    def test_search_filters_by_company_and_status(self):
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("application_list"),
            {"q": "North", "status": JobApplication.Status.INTERVIEW},
        )
        self.assertEqual(list(response.context["applications"]), [self.application])

    def test_users_cannot_edit_another_users_application(self):
        self.client.force_login(self.other_user)
        response = self.client.get(
            reverse("application_update", args=[self.application.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_create_application_assigns_current_user(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("application_create"),
            {
                "company": "Acme",
                "role": "Backend Engineer",
                "location": "Remote",
                "employment_type": "full_time",
                "date_applied": "2025-02-01",
                "status": "interview",
                "interview_date": "2025-02-15T10:30",
                "interview_notes": "Prepare a project walkthrough.",
            },
        )
        self.assertRedirects(response, reverse("application_list"))
        created = JobApplication.objects.get(company="Acme")
        self.assertEqual(created.user, self.user)
        self.assertEqual(created.interview_date.strftime("%Y-%m-%d %H:%M"), "2025-02-15 10:30")
        self.assertEqual(created.interview_notes, "Prepare a project walkthrough.")

    def test_signup_creates_profile_and_logs_user_in(self):
        response = self.client.post(
            reverse("signup"),
            {
                "first_name": "Taylor",
                "last_name": "Morgan",
                "username": "taylor_m",
                "email": "taylor@example.test",
                "password1": "Sailboat!River9284",
                "password2": "Sailboat!River9284",
            },
        )
        self.assertRedirects(response, reverse("dashboard"))
        user = get_user_model().objects.get(username="taylor_m")
        self.assertEqual(self.client.session["_auth_user_id"], str(user.pk))
        self.assertTrue(UserProfile.objects.filter(user=user).exists())
