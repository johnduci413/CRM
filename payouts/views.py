from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum

from .models import Payout
from .forms import PayoutForm, PayoutFilterForm, GeneratePayoutForm
from accounts.models import User


@login_required
def payout_list(request):
    payouts = Payout.objects.select_related("sales_rep", "approved_by")

    # Non-admins/managers only see their own
    if request.user.role not in ("admin", "sales_manager", "accountant"):
        payouts = payouts.filter(sales_rep=request.user)

    filter_form = PayoutFilterForm(request.GET)
    if filter_form.is_valid():
        if filter_form.cleaned_data.get("status"):
            payouts = payouts.filter(status=filter_form.cleaned_data["status"])
        if filter_form.cleaned_data.get("period"):
            payouts = payouts.filter(period_type=filter_form.cleaned_data["period"])
        if filter_form.cleaned_data.get("search"):
            q = filter_form.cleaned_data["search"]
            payouts = payouts.filter(
                Q(sales_rep__first_name__icontains=q)
                | Q(sales_rep__last_name__icontains=q)
            )

    total_pending = payouts.filter(status="pending").aggregate(t=Sum("total_payout"))["t"] or 0
    total_paid = payouts.filter(status="paid").aggregate(t=Sum("total_payout"))["t"] or 0

    return render(request, "payouts/payout_list.html", {
        "payouts": payouts,
        "filter_form": filter_form,
        "total_pending": total_pending,
        "total_paid": total_paid,
    })


@login_required
def payout_detail(request, pk):
    payout = get_object_or_404(Payout.objects.select_related("sales_rep", "approved_by"), pk=pk)
    if request.user.role not in ("admin", "sales_manager", "accountant") and payout.sales_rep != request.user:
        messages.error(request, "You do not have permission to view this payout.")
        return redirect("payouts:payout_list")
    return render(request, "payouts/payout_detail.html", {"payout": payout})


@login_required
def payout_create(request):
    if request.user.role not in ("admin", "sales_manager", "accountant"):
        messages.error(request, "You do not have permission to create payouts.")
        return redirect("payouts:payout_list")
    if request.method == "POST":
        form = PayoutForm(request.POST)
        if form.is_valid():
            payout = form.save()
            payout.calculate()
            messages.success(request, f"Payout created for {payout.sales_rep.get_full_name()}.")
            return redirect("payouts:payout_detail", pk=payout.pk)
    else:
        form = PayoutForm()
    return render(request, "payouts/payout_form.html", {"form": form, "title": "Create Payout"})


@login_required
def payout_edit(request, pk):
    if request.user.role not in ("admin", "sales_manager", "accountant"):
        messages.error(request, "You do not have permission to edit payouts.")
        return redirect("payouts:payout_list")
    payout = get_object_or_404(Payout, pk=pk)
    if request.method == "POST":
        form = PayoutForm(request.POST, instance=payout)
        if form.is_valid():
            form.save()
            messages.success(request, "Payout updated.")
            return redirect("payouts:payout_detail", pk=pk)
    else:
        form = PayoutForm(instance=payout)
    return render(request, "payouts/payout_form.html", {"form": form, "title": "Edit Payout"})


@login_required
def payout_approve(request, pk):
    if request.user.role not in ("admin", "sales_manager"):
        messages.error(request, "You do not have permission to approve payouts.")
        return redirect("payouts:payout_list")
    payout = get_object_or_404(Payout, pk=pk)
    if request.method == "POST":
        payout.status = "approved"
        payout.approved_by = request.user
        payout.save()
        messages.success(request, f"Payout approved for {payout.sales_rep.get_full_name()}.")
    return redirect("payouts:payout_detail", pk=pk)


@login_required
def generate_payouts(request):
    if request.user.role not in ("admin", "sales_manager", "accountant"):
        messages.error(request, "You do not have permission to generate payouts.")
        return redirect("payouts:payout_list")
    if request.method == "POST":
        form = GeneratePayoutForm(request.POST)
        if form.is_valid():
            period_start = form.cleaned_data["period_start"]
            period_end = form.cleaned_data["period_end"]
            period_type = form.cleaned_data["period_type"]

            reps = User.objects.filter(role__in=["sales_rep", "sales_manager"], is_active_employee=True)
            created_count = 0
            for rep in reps:
                payout, created = Payout.objects.get_or_create(
                    sales_rep=rep,
                    period_start=period_start,
                    period_end=period_end,
                    defaults={"period_type": period_type},
                )
                if created:
                    payout.calculate()
                    created_count += 1

            messages.success(request, f"Generated {created_count} payouts.")
            return redirect("payouts:payout_list")
    else:
        form = GeneratePayoutForm()
    return render(request, "payouts/generate_payouts.html", {"form": form})
