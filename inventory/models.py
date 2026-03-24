from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    sku = models.CharField(max_length=50, unique=True, verbose_name="SKU")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")

    # Pricing
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)

    # Inventory
    quantity_in_stock = models.IntegerField(default=0)
    reorder_level = models.IntegerField(default=10)
    reorder_quantity = models.IntegerField(default=50)

    # Details
    unit_of_measure = models.CharField(max_length=20, default="each")
    weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.sku} - {self.name}"

    @property
    def is_low_stock(self):
        return self.quantity_in_stock <= self.reorder_level

    @property
    def profit_margin(self):
        if self.unit_price and self.cost_price:
            return ((self.unit_price - self.cost_price) / self.unit_price) * 100
        return 0

    @property
    def stock_value(self):
        return self.quantity_in_stock * self.cost_price


class StockAdjustment(models.Model):
    REASON_CHOICES = [
        ("received", "Stock Received"),
        ("returned", "Customer Return"),
        ("damaged", "Damaged/Write-off"),
        ("correction", "Inventory Correction"),
        ("transfer", "Transfer"),
    ]

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="adjustments")
    quantity_change = models.IntegerField(help_text="Positive for additions, negative for removals")
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    notes = models.TextField(blank=True)
    adjusted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product.name}: {self.quantity_change:+d} ({self.get_reason_display()})"

    def save(self, *args, **kwargs):
        if not self.pk:
            self.product.quantity_in_stock += self.quantity_change
            self.product.save(update_fields=["quantity_in_stock"])
        super().save(*args, **kwargs)
