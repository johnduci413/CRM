from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.template.loader import render_to_string

from .models import Order, OrderItem
from .forms import OrderForm, OrderItemFormSet, OrderFilterForm


@login_required
def order_list(request):
    orders = Order.objects.select_related("customer", "sales_rep")
    filter_form = OrderFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data.get("status"):
            orders = orders.filter(status=filter_form.cleaned_data["status"])
        if filter_form.cleaned_data.get("payment_status"):
            orders = orders.filter(payment_status=filter_form.cleaned_data["payment_status"])
        if filter_form.cleaned_data.get("date_from"):
            orders = orders.filter(order_date__gte=filter_form.cleaned_data["date_from"])
        if filter_form.cleaned_data.get("date_to"):
            orders = orders.filter(order_date__lte=filter_form.cleaned_data["date_to"])
        if filter_form.cleaned_data.get("search"):
            q = filter_form.cleaned_data["search"]
            orders = orders.filter(
                Q(order_number__icontains=q)
                | Q(customer__company_name__icontains=q)
                | Q(tracking_number__icontains=q)
            )

    return render(request, "orders/order_list.html", {"orders": orders, "filter_form": filter_form})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("customer", "sales_rep", "created_by")
        .prefetch_related("items__product"),
        pk=pk,
    )
    return render(request, "orders/order_detail.html", {"order": order})


@login_required
def order_create(request):
    if request.method == "POST":
        form = OrderForm(request.POST)
        formset = OrderItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user
            if not order.sales_rep:
                order.sales_rep = request.user
            order.save()
            formset.instance = order
            items = formset.save()
            order.calculate_totals()
            # Deduct inventory
            for item in items:
                item.product.quantity_in_stock -= item.quantity
                item.product.save(update_fields=["quantity_in_stock"])
            messages.success(request, f"Order #{order.order_number} created.")
            return redirect("orders:order_detail", pk=order.pk)
    else:
        form = OrderForm(initial={"sales_rep": request.user})
        formset = OrderItemFormSet()
    return render(request, "orders/order_form.html", {
        "form": form,
        "formset": formset,
        "title": "Create New Order",
    })


@login_required
def order_edit(request, pk):
    order = get_object_or_404(Order, pk=pk)
    if request.method == "POST":
        form = OrderForm(request.POST, instance=order)
        formset = OrderItemFormSet(request.POST, instance=order)
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            order.calculate_totals()
            messages.success(request, f"Order #{order.order_number} updated.")
            return redirect("orders:order_detail", pk=pk)
    else:
        form = OrderForm(instance=order)
        formset = OrderItemFormSet(instance=order)
    return render(request, "orders/order_form.html", {
        "form": form,
        "formset": formset,
        "title": f"Edit Order #{order.order_number}",
    })


@login_required
def order_receipt(request, pk):
    order = get_object_or_404(
        Order.objects.select_related("customer", "sales_rep")
        .prefetch_related("items__product"),
        pk=pk,
    )
    return render(request, "orders/order_receipt.html", {"order": order})
