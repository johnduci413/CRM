from django.contrib import admin
from .models import Payout, CommissionRule


@admin.register(Payout)
class PayoutAdmin(admin.ModelAdmin):
    list_display = ["sales_rep", "period_start", "period_end", "total_sales", "commission_amount", "total_payout", "status"]
    list_filter = ["status", "period_type"]
    search_fields = ["sales_rep__first_name", "sales_rep__last_name"]


@admin.register(CommissionRule)
class CommissionRuleAdmin(admin.ModelAdmin):
    list_display = ["name", "min_sales", "max_sales", "commission_rate", "bonus_amount", "is_active"]
    list_filter = ["is_active"]
