from leads.models import Lead
from orders.models import Order


def crm_context(request):
    """Global context available to all templates."""
    context = {
        "company_name": "Enterprise CRM",
    }
    if request.user.is_authenticated:
        context["new_leads_count"] = Lead.objects.filter(status="new").count()
        context["pending_orders_count"] = Order.objects.filter(status="pending").count()
    return context
