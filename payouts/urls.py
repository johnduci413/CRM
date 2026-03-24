from django.urls import path
from . import views

app_name = "payouts"

urlpatterns = [
    path("", views.payout_list, name="payout_list"),
    path("create/", views.payout_create, name="payout_create"),
    path("generate/", views.generate_payouts, name="generate_payouts"),
    path("<int:pk>/", views.payout_detail, name="payout_detail"),
    path("<int:pk>/edit/", views.payout_edit, name="payout_edit"),
    path("<int:pk>/approve/", views.payout_approve, name="payout_approve"),
]
