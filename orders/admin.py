from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["order_number", "customer", "status", "payment_status", "total_amount", "sales_rep", "order_date"]
    list_filter = ["status", "payment_status", "order_date"]
    search_fields = ["order_number", "customer__company_name"]
    inlines = [OrderItemInline]
    readonly_fields = ["order_number"]
