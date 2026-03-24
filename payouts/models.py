from django.db import models
from django.conf import settings


class Payout(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("paid", "Paid"),
        ("rejected", "Rejected"),
    ]

    PERIOD_CHOICES = [
        ("weekly", "Weekly"),
        ("biweekly", "Bi-Weekly"),
        ("monthly", "Monthly"),
        ("quarterly", "Quarterly"),
    ]

    sales_rep = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="payouts",
    )

    # Period
    period_type = models.CharField(max_length=20, choices=PERIOD_CHOICES, default="monthly")
    period_start = models.DateField()
    period_end = models.DateField()

    # Amounts
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    commission_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    bonus_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_payout = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Details
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    orders_count = models.IntegerField(default=0)
    notes = models.TextField(blank=True)

    # Payment info
    payment_method = models.CharField(max_length=50, blank=True)
    payment_reference = models.CharField(max_length=100, blank=True)
    paid_date = models.DateField(null=True, blank=True)

    # Meta
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_payouts",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-period_end"]
        unique_together = ["sales_rep", "period_start", "period_end"]

    def __str__(self):
        return f"Payout for {self.sales_rep.get_full_name()} ({self.period_start} - {self.period_end})"

    def calculate(self):
        from orders.models import Order
        orders = Order.objects.filter(
            sales_rep=self.sales_rep,
            status__in=["completed", "shipped", "delivered"],
            order_date__gte=self.period_start,
            order_date__lte=self.period_end,
        )
        self.orders_count = orders.count()
        self.total_sales = orders.aggregate(total=models.Sum("total_amount"))["total"] or 0
        self.commission_rate = self.sales_rep.commission_rate
        self.commission_amount = self.total_sales * (self.commission_rate / 100)
        self.total_payout = self.commission_amount + self.bonus_amount - self.deductions
        self.save()


class CommissionRule(models.Model):
    name = models.CharField(max_length=100)
    min_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    max_sales = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2)
    bonus_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["min_sales"]

    def __str__(self):
        return f"{self.name} ({self.commission_rate}%)"
