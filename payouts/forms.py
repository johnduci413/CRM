from django import forms
from .models import Payout


class PayoutForm(forms.ModelForm):
    class Meta:
        model = Payout
        fields = [
            "sales_rep", "period_type", "period_start", "period_end",
            "bonus_amount", "deductions", "status", "notes",
            "payment_method", "payment_reference", "paid_date",
        ]
        widgets = {
            "sales_rep": forms.Select(attrs={"class": "form-select"}),
            "period_type": forms.Select(attrs={"class": "form-select"}),
            "period_start": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "period_end": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "bonus_amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "deductions": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "payment_method": forms.TextInput(attrs={"class": "form-control"}),
            "payment_reference": forms.TextInput(attrs={"class": "form-control"}),
            "paid_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        }


class PayoutFilterForm(forms.Form):
    status = forms.ChoiceField(
        choices=[("", "All Statuses")] + Payout.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    period = forms.ChoiceField(
        choices=[("", "All Periods")] + Payout.PERIOD_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Search by rep name..."}),
    )


class GeneratePayoutForm(forms.Form):
    period_start = forms.DateField(widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}))
    period_end = forms.DateField(widget=forms.DateInput(attrs={"class": "form-control", "type": "date"}))
    period_type = forms.ChoiceField(
        choices=Payout.PERIOD_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
