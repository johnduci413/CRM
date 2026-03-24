from django import forms
from .models import Customer, CustomerNote


class CustomerForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "company_name", "contact_first_name", "contact_last_name",
            "email", "phone", "secondary_phone", "website",
            "address", "city", "state", "zip_code", "country",
            "status", "tier", "industry", "tax_id",
            "credit_limit", "payment_terms",
            "assigned_to", "notes",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_first_name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "secondary_phone": forms.TextInput(attrs={"class": "form-control"}),
            "website": forms.URLInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "city": forms.TextInput(attrs={"class": "form-control"}),
            "state": forms.TextInput(attrs={"class": "form-control"}),
            "zip_code": forms.TextInput(attrs={"class": "form-control"}),
            "country": forms.TextInput(attrs={"class": "form-control"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "tier": forms.Select(attrs={"class": "form-select"}),
            "industry": forms.TextInput(attrs={"class": "form-control"}),
            "tax_id": forms.TextInput(attrs={"class": "form-control"}),
            "credit_limit": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "payment_terms": forms.TextInput(attrs={"class": "form-control"}),
            "assigned_to": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class CustomerNoteForm(forms.ModelForm):
    class Meta:
        model = CustomerNote
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Add a note..."}),
        }


class CustomerFilterForm(forms.Form):
    status = forms.ChoiceField(
        choices=[("", "All Statuses")] + Customer.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    tier = forms.ChoiceField(
        choices=[("", "All Tiers")] + Customer.TIER_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Search customers..."}),
    )
