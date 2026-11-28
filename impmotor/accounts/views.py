from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.http import HttpResponse
from .forms import RegisterForm

#temp
def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("catalogue:car_list")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})

def profile_view(request):
    return HttpResponse("Profile (coming soon)")