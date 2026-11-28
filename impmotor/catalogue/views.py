from django.http import HttpResponse, JsonResponse


def car_list(request):
    return HttpResponse("Catalogue list (coming soon)")


def car_detail(request, pk):
    return HttpResponse(f"Car detail #{pk} (coming soon)")


def car_create(request):
    return HttpResponse("Add car (coming soon)")


def car_update(request, pk):
    return HttpResponse(f"Edit car #{pk} (coming soon)")


def car_delete(request, pk):
    return HttpResponse(f"Delete car #{pk} (coming soon)")


def analytics_dashboard(request):
    return HttpResponse("Analytics dashboard (coming soon)")


def analytics_data_api(request):
    return JsonResponse({})