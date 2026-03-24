from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ["username", "full_name", "email", "role", "department", "is_active_employee"]
    list_filter = ["role", "is_active_employee", "department"]
    fieldsets = BaseUserAdmin.fieldsets + (
        ("CRM Info", {
            "fields": ("role", "phone", "department", "hire_date", "commission_rate", "is_active_employee", "notes", "profile_picture"),
        }),
    )
