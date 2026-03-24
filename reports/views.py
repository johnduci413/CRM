from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F, Avg
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal

from orders.models import Order
from leads.models import Lead
from customers.models import Customer
from accounts.models import User
from inventory.models import Product
from payouts.models import Payout


@login_required
def sales_report(request):
    days = int(request.GET.get("days", 30))
    start_date = timezone.now().date() - timedelta(days=days)

    orders = Order.objects.filter(
        order_date__gte=start_date,
        status__in=["completed", "shipped", "delivered"],
    )

    total_revenue = orders.aggregate(t=Sum("total_amount"))["t"] or 0
    total_orders = orders.count()
    avg_order_value = orders.aggregate(a=Avg("total_amount"))["a"] or 0

    # Sales by rep
    sales_by_rep = (
        User.objects.filter(role__in=["sales_rep", "sales_manager"])
        .annotate(
            rep_orders=Count("assigned_orders", filter=Q(
                assigned_orders__order_date__gte=start_date,
                assigned_orders__status__in=["completed", "shipped", "delivered"],
            )),
            rep_revenue=Sum("assigned_orders__total_amount", filter=Q(
                assigned_orders__order_date__gte=start_date,
                assigned_orders__status__in=["completed", "shipped", "delivered"],
            )),
        )
        .order_by("-rep_revenue")
    )

    # Top products
    from orders.models import OrderItem
    top_products = (
        OrderItem.objects.filter(
            order__order_date__gte=start_date,
            order__status__in=["completed", "shipped", "delivered"],
        )
        .values("product__name")
        .annotate(
            total_qty=Sum("quantity"),
            total_rev=Sum(F("quantity") * F("unit_price")),
        )
        .order_by("-total_rev")[:10]
    )

    context = {
        "days": days,
        "start_date": start_date,
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "avg_order_value": avg_order_value,
        "sales_by_rep": sales_by_rep,
        "top_products": top_products,
    }
    return render(request, "reports/sales_report.html", context)


@login_required
def lead_report(request):
    days = int(request.GET.get("days", 30))
    start_date = timezone.now().date() - timedelta(days=days)

    leads = Lead.objects.filter(created_at__date__gte=start_date)

    total_leads = leads.count()
    leads_by_status = leads.values("status").annotate(count=Count("id")).order_by("-count")
    leads_by_source = leads.values("source").annotate(count=Count("id")).order_by("-count")

    conversion_rate = Decimal(0)
    if total_leads > 0:
        won = leads.filter(status="won").count()
        conversion_rate = (Decimal(won) / Decimal(total_leads)) * 100

    # Leads by rep
    leads_by_rep = (
        User.objects.filter(role__in=["sales_rep", "sales_manager"])
        .annotate(
            rep_leads=Count("assigned_leads", filter=Q(assigned_leads__created_at__date__gte=start_date)),
            rep_won=Count("assigned_leads", filter=Q(
                assigned_leads__created_at__date__gte=start_date,
                assigned_leads__status="won",
            )),
        )
        .order_by("-rep_leads")
    )

    context = {
        "days": days,
        "start_date": start_date,
        "total_leads": total_leads,
        "leads_by_status": leads_by_status,
        "leads_by_source": leads_by_source,
        "conversion_rate": conversion_rate,
        "leads_by_rep": leads_by_rep,
    }
    return render(request, "reports/lead_report.html", context)


@login_required
def inventory_report(request):
    products = Product.objects.select_related("category")

    total_products = products.count()
    total_value = products.aggregate(t=Sum(F("quantity_in_stock") * F("cost_price")))["t"] or 0
    low_stock = products.filter(quantity_in_stock__lte=F("reorder_level"))
    out_of_stock = products.filter(quantity_in_stock=0)

    # By category
    from inventory.models import Category
    by_category = (
        Category.objects.annotate(
            product_count=Count("products"),
            total_stock=Sum("products__quantity_in_stock"),
            category_value=Sum(F("products__quantity_in_stock") * F("products__cost_price")),
        )
        .order_by("-category_value")
    )

    context = {
        "total_products": total_products,
        "total_value": total_value,
        "low_stock": low_stock,
        "out_of_stock": out_of_stock,
        "by_category": by_category,
    }
    return render(request, "reports/inventory_report.html", context)


@login_required
def payout_report(request):
    days = int(request.GET.get("days", 90))
    start_date = timezone.now().date() - timedelta(days=days)

    payouts = Payout.objects.filter(period_end__gte=start_date).select_related("sales_rep")

    total_commissions = payouts.aggregate(t=Sum("commission_amount"))["t"] or 0
    total_paid = payouts.filter(status="paid").aggregate(t=Sum("total_payout"))["t"] or 0
    total_pending = payouts.filter(status="pending").aggregate(t=Sum("total_payout"))["t"] or 0

    context = {
        "days": days,
        "start_date": start_date,
        "payouts": payouts,
        "total_commissions": total_commissions,
        "total_paid": total_paid,
        "total_pending": total_pending,
    }
    return render(request, "reports/payout_report.html", context)
