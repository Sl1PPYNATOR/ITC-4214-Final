from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from catalogue.models import Car
from interactions.recommender import get_recommended_cars
from .forms import ContactForm


def index(request):
    """Render the home page with the 3 newest pictured vehicles and personalized recommendations."""
    recent_cars = list(
        Car.objects.filter(is_available=True, image__isnull=False)
        .exclude(image="")
        .order_by("-created_at")[:3]
    )
    # Fetch up to 4 recommended vehicles tailored to the current user (or fallback picks if anonymous)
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
    """Handle contact form display and submission (supports both AJAX JSON and standard POST)."""
    # Detect jQuery AJAX requests via the X-Requested-With header
    is_ajax = request.headers.get("x-requested-with") == "XMLHttpRequest"

    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            # Associate the inquiry with the logged-in user when available
            if request.user.is_authenticated:
                inquiry.user = request.user
            inquiry.save()

            # Return a 201 JSON payload so contact.js can populate and open the confirmation modal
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

            # Fallback for non-JS/standard form submissions (Post/Redirect/Get pattern)
            messages.success(request, "Thank you! Your message has been sent.")
            return redirect("home:contact")

        # Return structured field-level validation errors as 400 JSON for AJAX requests
        if is_ajax:
            errors = {
                field: [err["message"] for err in err_list]
                for field, err_list in form.errors.get_json_data().items()
            }
            return JsonResponse({"ok": False, "errors": errors}, status=400)
    else:
        # Prefill name and email for authenticated users
        initial = {}
        if request.user.is_authenticated:
            full_name = request.user.get_full_name().strip()
            if full_name:
                initial["name"] = full_name[:50]
            if request.user.email:
                initial["email"] = request.user.email[:50]
        form = ContactForm(initial=initial)

    return render(request, "home/contact.html", {"form": form})