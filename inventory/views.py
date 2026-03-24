from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, F, Sum

from .models import Product, Category, StockAdjustment
from .forms import ProductForm, CategoryForm, StockAdjustmentForm, ProductFilterForm


@login_required
def product_list(request):
    products = Product.objects.select_related("category")
    filter_form = ProductFilterForm(request.GET)

    if filter_form.is_valid():
        if filter_form.cleaned_data.get("category"):
            products = products.filter(category=filter_form.cleaned_data["category"])
        stock_status = filter_form.cleaned_data.get("stock_status")
        if stock_status == "low":
            products = products.filter(quantity_in_stock__lte=F("reorder_level"), quantity_in_stock__gt=0)
        elif stock_status == "out":
            products = products.filter(quantity_in_stock=0)
        elif stock_status == "ok":
            products = products.filter(quantity_in_stock__gt=F("reorder_level"))
        if filter_form.cleaned_data.get("search"):
            q = filter_form.cleaned_data["search"]
            products = products.filter(Q(name__icontains=q) | Q(sku__icontains=q) | Q(description__icontains=q))

    total_value = products.aggregate(total=Sum(F("quantity_in_stock") * F("cost_price")))["total"] or 0

    return render(request, "inventory/product_list.html", {
        "products": products,
        "filter_form": filter_form,
        "total_value": total_value,
    })


@login_required
def product_detail(request, pk):
    product = get_object_or_404(Product.objects.select_related("category"), pk=pk)
    adjustments = product.adjustments.select_related("adjusted_by").all()[:20]
    return render(request, "inventory/product_detail.html", {"product": product, "adjustments": adjustments})


@login_required
def product_create(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{form.instance.name}' created.")
            return redirect("inventory:product_detail", pk=form.instance.pk)
    else:
        form = ProductForm()
    return render(request, "inventory/product_form.html", {"form": form, "title": "Add New Product"})


@login_required
def product_edit(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f"Product '{product.name}' updated.")
            return redirect("inventory:product_detail", pk=pk)
    else:
        form = ProductForm(instance=product)
    return render(request, "inventory/product_form.html", {"form": form, "title": f"Edit: {product.name}"})


@login_required
def stock_adjust(request, pk):
    product = get_object_or_404(Product, pk=pk)
    if request.method == "POST":
        form = StockAdjustmentForm(request.POST)
        if form.is_valid():
            adj = form.save(commit=False)
            adj.product = product
            adj.adjusted_by = request.user
            adj.save()
            messages.success(request, f"Stock adjusted for '{product.name}'.")
            return redirect("inventory:product_detail", pk=pk)
    else:
        form = StockAdjustmentForm()
    return render(request, "inventory/stock_adjust.html", {"form": form, "product": product})


@login_required
def category_list(request):
    categories = Category.objects.all()
    return render(request, "inventory/category_list.html", {"categories": categories})


@login_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, f"Category '{form.instance.name}' created.")
            return redirect("inventory:category_list")
    else:
        form = CategoryForm()
    return render(request, "inventory/category_form.html", {"form": form, "title": "Add Category"})
