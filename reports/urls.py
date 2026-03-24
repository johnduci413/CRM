from django.urls import path
from . import views

app_name = "reports"

urlpatterns = [
    path("sales/", views.sales_report, name="sales_report"),
    path("leads/", views.lead_report, name="lead_report"),
    path("inventory/", views.inventory_report, name="inventory_report"),
    path("payouts/", views.payout_report, name="payout_report"),
]
