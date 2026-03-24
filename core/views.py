from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta

from leads.models import Lead
from customers.models import Customer
from orders.models import Order
from inventory.models import Product


@login_required
def dashboard(request):
    today = timezone.now().date()
    thirty_days_ago = today - timedelta(days=30)

    # Key metrics
    new_leads = Lead.objects.filter(status="new").count()
    total_leads = Lead.objects.count()
    total_customers = Customer.objects.count()
    total_products = Product.objects.count()
    low_stock_products = Product.objects.filter(
        quantity_in_stock__lte=F("reorder_level")
    ).count()

    # Order stats
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status="pending").count()
    monthly_revenue = (
        Order.objects.filter(
            status__in=["completed", "shipped", "delivered"],
            created_at__date__gte=thirty_days_ago,
        ).aggregate(total=Sum("total_amount"))["total"]
        or 0
    )

    # Recent activity
    recent_leads = Lead.objects.order_by("-created_at")[:5]
    recent_orders = Order.objects.order_by("-created_at")[:5]
    recent_customers = Customer.objects.order_by("-created_at")[:5]

    # Sales rep performance (current month)
    from accounts.models import User

    top_reps = (
        User.objects.filter(role__in=["sales_rep", "sales_manager"])
        .annotate(
            order_count=Count(
                "assigned_orders",
                filter=Q(assigned_orders__created_at__date__gte=thirty_days_ago),
            ),
            revenue=Sum(
                "assigned_orders__total_amount",
                filter=Q(
                    assigned_orders__created_at__date__gte=thirty_days_ago,
                    assigned_orders__status__in=["completed", "shipped", "delivered"],
                ),
            ),
        )
        .order_by("-revenue")[:5]
    )

    context = {
        "total_leads": total_leads,
        "new_leads": new_leads,
        "total_customers": total_customers,
        "total_products": total_products,
        "low_stock_products": low_stock_products,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "monthly_revenue": monthly_revenue,
        "recent_leads": recent_leads,
        "recent_orders": recent_orders,
        "recent_customers": recent_customers,
        "top_reps": top_reps,
    }

    return render(request, "core/dashboard.html", context)
