from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum

from .models import Customer, CustomerNote
from .forms import CustomerForm, CustomerNoteForm, CustomerFilterForm


@login_required
def customer_list(request):
    customers = Customer.objects.select_related("assigned_to")
    filter_form = CustomerFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data.get("status"):
            customers = customers.filter(status=filter_form.cleaned_data["status"])
        if filter_form.cleaned_data.get("tier"):
            customers = customers.filter(tier=filter_form.cleaned_data["tier"])
        if filter_form.cleaned_data.get("search"):
            q = filter_form.cleaned_data["search"]
            customers = customers.filter(
                Q(company_name__icontains=q)
                | Q(contact_first_name__icontains=q)
                | Q(contact_last_name__icontains=q)
                | Q(email__icontains=q)
                | Q(phone__icontains=q)
            )

    return render(request, "customers/customer_list.html", {"customers": customers, "filter_form": filter_form})


@login_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer.objects.select_related("assigned_to", "created_by"), pk=pk)
    notes = customer.customer_notes.select_related("author").all()
    orders = customer.orders.all().order_by("-created_at")[:10]

    total_spent = customer.orders.filter(
        status__in=["completed", "shipped", "delivered"]
    ).aggregate(total=Sum("total_amount"))["total"] or 0

    if request.method == "POST":
        note_form = CustomerNoteForm(request.POST)
        if note_form.is_valid():
            note = note_form.save(commit=False)
            note.customer = customer
            note.author = request.user
            note.save()
            messages.success(request, "Note added.")
            return redirect("customers:customer_detail", pk=pk)
    else:
        note_form = CustomerNoteForm()

    return render(request, "customers/customer_detail.html", {
        "customer": customer,
        "notes": notes,
        "orders": orders,
        "total_spent": total_spent,
        "note_form": note_form,
    })


@login_required
def customer_create(request):
    if request.method == "POST":
        form = CustomerForm(request.POST)
        if form.is_valid():
            customer = form.save(commit=False)
            customer.created_by = request.user
            customer.save()
            messages.success(request, f"Customer '{customer.company_name}' created.")
            return redirect("customers:customer_detail", pk=customer.pk)
    else:
        form = CustomerForm()
    return render(request, "customers/customer_form.html", {"form": form, "title": "Add New Customer"})


@login_required
def customer_edit(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        form = CustomerForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, f"Customer '{customer.company_name}' updated.")
            return redirect("customers:customer_detail", pk=pk)
    else:
        form = CustomerForm(instance=customer)
    return render(request, "customers/customer_form.html", {"form": form, "title": f"Edit: {customer.company_name}"})


@login_required
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    if request.method == "POST":
        customer.delete()
        messages.success(request, f"Customer '{customer.company_name}' deleted.")
        return redirect("customers:customer_list")
    return render(request, "customers/customer_confirm_delete.html", {"customer": customer})
