from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from catalogue.models import Car
from interactions.recommender import get_recommended_cars
from .forms import ContactForm


def index(request):
    recent_cars = list(
        Car.objects.filter(is_available=True, image__isnull=False)
        .exclude(image="")
        .order_by("-created_at")[:3]
    )
    recommended_cars = get_recommended_cars(request.user, limit=4)
    return render(
        request,
        "home/index.html",
        {
            "recent_cars": recent_cars,
            "recommended_cars": recommended_cars,
        },
    )


def about(request):
    return render(request, "home/about.html")

def contact(request):
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"

    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            if request.user.is_authenticated:
                inquiry.user = request.user
            inquiry.save()

            if is_ajax:
                return JsonResponse(
                    {
                        "ok": True,
                        "data": {
                            "name": inquiry.name,
                            "email": inquiry.email,
                            "subject": inquiry.subject,
                            "message": inquiry.message,
                        },
                    },
                    status=201,
                )

            messages.success(request, "Thank you! Your message has been sent.")
            return redirect("home:contact")

        if is_ajax:
            errors = {
                field: [err["message"] for err in err_list]
                for field, err_list in form.errors.get_json_data().items()
            }
            return JsonResponse({"ok": False, "errors": errors}, status=400)
    else:
        initial = {}
        if request.user.is_authenticated:
            full_name = request.user.get_full_name().strip()
            if full_name:
                initial["name"] = full_name[:50]
            if request.user.email:
                initial["email"] = request.user.email[:50]
        form = ContactForm(initial=initial)

    return render(request, "home/contact.html", {"form": form})