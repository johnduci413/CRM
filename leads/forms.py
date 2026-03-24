from django import forms
from .models import Lead, LeadNote


class LeadForm(forms.ModelForm):
    class Meta:
        model = Lead
        fields = [
            "company_name", "contact_first_name", "contact_last_name",
            "email", "phone", "website", "address",
            "status", "source", "priority", "estimated_value",
            "assigned_to", "description", "notes", "next_follow_up",
        ]
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_first_name": forms.TextInput(attrs={"class": "form-control"}),
            "contact_last_name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
            "phone": forms.TextInput(attrs={"class": "form-control"}),
            "website": forms.URLInput(attrs={"class": "form-control"}),
            "address": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "source": forms.Select(attrs={"class": "form-select"}),
            "priority": forms.Select(attrs={"class": "form-select"}),
            "estimated_value": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "assigned_to": forms.Select(attrs={"class": "form-select"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "notes": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "next_follow_up": forms.DateTimeInput(attrs={"class": "form-control", "type": "datetime-local"}),
        }


class LeadNoteForm(forms.ModelForm):
    class Meta:
        model = LeadNote
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Add a note..."}),
        }


class LeadFilterForm(forms.Form):
    status = forms.ChoiceField(
        choices=[("", "All Statuses")] + Lead.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    source = forms.ChoiceField(
        choices=[("", "All Sources")] + Lead.SOURCE_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    priority = forms.ChoiceField(
        choices=[("", "All Priorities")] + Lead.PRIORITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Search leads..."}),
    )
