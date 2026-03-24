from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import User
from .forms import LoginForm, UserProfileForm, UserManagementForm


def login_view(request):
    if request.user.is_authenticated:
        return redirect("core:dashboard")
    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.full_name}!")
            return redirect(request.GET.get("next", "core:dashboard"))
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("accounts:login")


@login_required
def profile(request):
    if request.method == "POST":
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
    else:
        form = UserProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})


@login_required
def user_list(request):
    if request.user.role not in ("admin", "sales_manager"):
        messages.error(request, "You do not have permission to view this page.")
        return redirect("core:dashboard")
    users = User.objects.all()
    return render(request, "accounts/user_list.html", {"users": users})


@login_required
def user_create(request):
    if request.user.role != "admin":
        messages.error(request, "Only administrators can create users.")
        return redirect("core:dashboard")
    if request.method == "POST":
        form = UserManagementForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            password = form.cleaned_data.get("password1")
            if password:
                user.set_password(password)
            else:
                user.set_unusable_password()
            user.save()
            messages.success(request, f"User {user.username} created successfully.")
            return redirect("accounts:user_list")
    else:
        form = UserManagementForm()
    return render(request, "accounts/user_form.html", {"form": form, "title": "Create User"})


@login_required
def user_edit(request, pk):
    if request.user.role != "admin":
        messages.error(request, "Only administrators can edit users.")
        return redirect("core:dashboard")
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        form = UserManagementForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, f"User {user.username} updated successfully.")
            return redirect("accounts:user_list")
    else:
        form = UserManagementForm(instance=user)
    return render(request, "accounts/user_form.html", {"form": form, "title": f"Edit User: {user.full_name}"})
