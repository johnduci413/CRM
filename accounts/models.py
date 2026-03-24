from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ("admin", "Administrator"),
        ("sales_manager", "Sales Manager"),
        ("sales_rep", "Sales Representative"),
        ("inventory_manager", "Inventory Manager"),
        ("accountant", "Accountant"),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="sales_rep")
    phone = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Commission percentage (e.g., 10.00 for 10%)")
    is_active_employee = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)

    class Meta:
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def full_name(self):
        return self.get_full_name() or self.username
