from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib.auth.models import User
from .forms import ProfileUpdateForm

@login_required
def about_me_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('myauth:about-me')
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'myauth/about-me.html', {'form': form})

@login_required
def users_list_view(request):
    users = User.objects.all()
    return render(request, 'myauth/users_list.html', {'users': users})

@login_required
def user_detail_view(request, pk):
    user_obj = get_object_or_404(User, pk=pk)
    return render(request, 'myauth/user_detail.html', {'user_obj': user_obj})

@login_required
def user_profile_update_view(request, pk):
    target = get_object_or_404(User, pk=pk)
    if not (request.user.is_staff or request.user == target):
        raise PermissionDenied
    profile = target.profile
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('myauth:user-detail', pk=pk)
    else:
        form = ProfileUpdateForm(instance=profile)
    return render(request, 'myauth/profile_update.html', {'form': form, 'user_obj': target})
