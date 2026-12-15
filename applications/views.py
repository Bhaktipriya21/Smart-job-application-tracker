from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import JobApplicationForm, ProfileForm, SignUpForm
from .models import JobApplication, UserProfile


@login_required
def dashboard(request):
    applications = JobApplication.objects.filter(user=request.user)
    status_counts = {
        status: applications.filter(status=status).count()
        for status, _label in JobApplication.Status.choices
    }
    recent_applications = applications[:5]
    upcoming_interviews = applications.filter(
        interview_date__gte=timezone.now(),
        status=JobApplication.Status.INTERVIEW,
    ).order_by("interview_date")[:4]

    context = {
        "total_applications": applications.count(),
        "interview_count": status_counts[JobApplication.Status.INTERVIEW],
        "selection_count": status_counts[JobApplication.Status.SELECTED],
        "response_rate": round(
            (status_counts[JobApplication.Status.INTERVIEW]
             + status_counts[JobApplication.Status.SELECTED]
             + status_counts[JobApplication.Status.REJECTED])
            / applications.count() * 100
        ) if applications.exists() else 0,
        "status_counts": status_counts,
        "status_labels": [label for _key, label in JobApplication.Status.choices],
        "chart_values": [status_counts[key] for key, _label in JobApplication.Status.choices],
        "recent_applications": recent_applications,
        "upcoming_interviews": upcoming_interviews,
    }
    return render(request, "applications/dashboard.html", context)


@login_required
def application_list(request):
    applications = JobApplication.objects.filter(user=request.user)
    query = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if query:
        applications = applications.filter(
            Q(company__icontains=query)
            | Q(role__icontains=query)
            | Q(location__icontains=query)
        )
    valid_statuses = {key for key, _label in JobApplication.Status.choices}
    if status in valid_statuses:
        applications = applications.filter(status=status)
    return render(
        request,
        "applications/application_list.html",
        {
            "applications": applications,
            "query": query,
            "selected_status": status,
            "status_choices": JobApplication.Status.choices,
        },
    )


@login_required
def application_create(request):
    form = JobApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.user = request.user
        application.save()
        messages.success(request, "Application added to your tracker.")
        return redirect("application_list")
    return render(request, "applications/application_form.html", {"form": form, "is_edit": False})


@login_required
def application_update(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    form = JobApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Application updated.")
        return redirect("application_list")
    return render(
        request,
        "applications/application_form.html",
        {"form": form, "is_edit": True, "application": application},
    )


@login_required
def application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == "POST":
        application.delete()
        messages.success(request, "Application deleted.")
        return redirect("application_list")
    return render(request, "applications/application_confirm_delete.html", {"application": application})


@login_required
def profile(request):
    profile, _created = UserProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your profile has been saved.")
        return redirect("profile")
    return render(request, "applications/profile.html", {"form": form})


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        UserProfile.objects.create(user=user)
        login(request, user)
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})
