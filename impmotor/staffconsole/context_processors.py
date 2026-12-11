from home.models import ContactMessage

# Context processor to provide the count of unread messages for staff users across all templates.
def unread_messages_count(request):
    if request.user.is_authenticated and request.user.is_staff:
        return {"unread_count": ContactMessage.objects.filter(is_read=False).count()}
    return {}