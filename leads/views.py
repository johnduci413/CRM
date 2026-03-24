from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q

from .models import Lead, LeadNote
from .forms import LeadForm, LeadNoteForm, LeadFilterForm


@login_required
def lead_list(request):
    leads = Lead.objects.select_related("assigned_to")
    filter_form = LeadFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data.get("status"):
            leads = leads.filter(status=filter_form.cleaned_data["status"])
        if filter_form.cleaned_data.get("source"):
            leads = leads.filter(source=filter_form.cleaned_data["source"])
        if filter_form.cleaned_data.get("priority"):
            leads = leads.filter(priority=filter_form.cleaned_data["priority"])
        if filter_form.cleaned_data.get("search"):
            q = filter_form.cleaned_data["search"]
            leads = leads.filter(
                Q(company_name__icontains=q)
                | Q(contact_first_name__icontains=q)
                | Q(contact_last_name__icontains=q)
                | Q(email__icontains=q)
                | Q(phone__icontains=q)
            )

    return render(request, "leads/lead_list.html", {"leads": leads, "filter_form": filter_form})


@login_required
def lead_detail(request, pk):
    lead = get_object_or_404(Lead.objects.select_related("assigned_to", "created_by"), pk=pk)
    notes = lead.lead_notes.select_related("author").all()

    if request.method == "POST":
        note_form = LeadNoteForm(request.POST)
        if note_form.is_valid():
            note = note_form.save(commit=False)
            note.lead = lead
            note.author = request.user
            note.save()
            messages.success(request, "Note added.")
            return redirect("leads:lead_detail", pk=pk)
    else:
        note_form = LeadNoteForm()

    return render(request, "leads/lead_detail.html", {
        "lead": lead,
        "notes": notes,
        "note_form": note_form,
    })


@login_required
def lead_create(request):
    if request.method == "POST":
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save(commit=False)
            lead.created_by = request.user
            lead.save()
            messages.success(request, f"Lead '{lead.company_name}' created.")
            return redirect("leads:lead_detail", pk=lead.pk)
    else:
        form = LeadForm()
    return render(request, "leads/lead_form.html", {"form": form, "title": "Create New Lead"})


@login_required
def lead_edit(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == "POST":
        form = LeadForm(request.POST, instance=lead)
        if form.is_valid():
            form.save()
            messages.success(request, f"Lead '{lead.company_name}' updated.")
            return redirect("leads:lead_detail", pk=pk)
    else:
        form = LeadForm(instance=lead)
    return render(request, "leads/lead_form.html", {"form": form, "title": f"Edit Lead: {lead.company_name}"})


@login_required
def lead_delete(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == "POST":
        lead.delete()
        messages.success(request, f"Lead '{lead.company_name}' deleted.")
        return redirect("leads:lead_list")
    return render(request, "leads/lead_confirm_delete.html", {"lead": lead})


@login_required
def lead_convert(request, pk):
    lead = get_object_or_404(Lead, pk=pk)
    if request.method == "POST":
        from customers.models import Customer
        customer = Customer.objects.create(
            company_name=lead.company_name,
            contact_first_name=lead.contact_first_name,
            contact_last_name=lead.contact_last_name,
            email=lead.email,
            phone=lead.phone,
            website=lead.website,
            address=lead.address,
            assigned_to=lead.assigned_to,
            notes=f"Converted from lead. Original notes: {lead.notes}",
            created_by=request.user,
        )
        lead.status = "won"
        lead.save()
        messages.success(request, f"Lead converted to customer: {customer.company_name}")
        return redirect("customers:customer_detail", pk=customer.pk)
    return render(request, "leads/lead_convert.html", {"lead": lead})
