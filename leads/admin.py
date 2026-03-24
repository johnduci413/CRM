from django.contrib import admin
from .models import Lead, LeadNote


class LeadNoteInline(admin.TabularInline):
    model = LeadNote
    extra = 0


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ["company_name", "contact_full_name", "status", "priority", "source", "assigned_to", "created_at"]
    list_filter = ["status", "priority", "source", "created_at"]
    search_fields = ["company_name", "contact_first_name", "contact_last_name", "email"]
    inlines = [LeadNoteInline]
