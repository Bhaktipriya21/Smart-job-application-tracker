from django.contrib import admin

from .models import JobApplication, UserProfile


@admin.register(JobApplication)
class JobApplicationAdmin(admin.ModelAdmin):
    list_display = ("role", "company", "user", "status", "date_applied", "interview_date")
    list_filter = ("status", "employment_type", "date_applied")
    search_fields = ("role", "company", "user__username")


admin.site.register(UserProfile)
