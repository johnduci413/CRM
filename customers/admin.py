from django.contrib import admin
from .models import Customer, CustomerNote


class CustomerNoteInline(admin.TabularInline):
    model = CustomerNote
    extra = 0


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["company_name", "contact_full_name", "status", "tier", "assigned_to", "created_at"]
    list_filter = ["status", "tier", "created_at"]
    search_fields = ["company_name", "contact_first_name", "contact_last_name", "email"]
    inlines = [CustomerNoteInline]
