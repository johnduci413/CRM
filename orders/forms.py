from django import forms
from django.forms import inlineformset_factory
from .models import Order, OrderItem
from customers.models import Customer
from inventory.models import Product


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "customer", "status", "payment_status",
            "tax_rate", "discount_amount", "shipping_cost",
            "shipping_address", "shipping_method", "tracking_number",
            "sales_rep", "notes", "internal_notes",
            "shipped_date", "delivered_date",
        ]
        widgets = {
            "customer": forms.Select(attrs={"class": "form-select"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "payment_status": forms.Select(attrs={"class": "form-select"}),
            "tax_rate": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "discount_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "shipping_cost": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "shipping_address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "shipping_method": forms.TextInput(attrs={"class": "form-control"}),
            "tracking_number": forms.TextInput(attrs={"class": "form-control"}),
            "sales_rep": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "internal_notes": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "shipped_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "delivered_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class OrderItemForm(forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ["product", "description", "quantity", "unit_price", "discount_percent"]
        widgets = {
            "product": forms.Select(attrs={"class": "form-select"}),
            "description": forms.TextInput(attrs={"class": "form-control"}),
            "quantity": forms.NumberInput(attrs={"class": "form-control", "min": "1"}),
            "unit_price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "discount_percent": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }


OrderItemFormSet = inlineformset_factory(
    Order, OrderItem, form=OrderItemForm,
    extra=3, can_delete=True,
)


class OrderFilterForm(forms.Form):
    status = forms.ChoiceField(
        choices=[("", "All Statuses")] + Order.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    payment_status = forms.ChoiceField(
        choices=[("", "All Payment Statuses")] + Order.PAYMENT_STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Search orders..."}),
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}),
    )
