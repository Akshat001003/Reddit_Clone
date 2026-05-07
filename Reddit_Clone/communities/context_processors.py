from .models import Notification

def unread_notifications(request):
    # If the user isn't logged in, they definitely don't have notifications
    if not request.user.is_authenticated:
        return {'has_unread': False}
    
    # Check if this specific user has ANY notifications where is_read is False
    has_unread = Notification.objects.filter(recipient=request.user, is_read=False).exists()
    
    # This makes {{ has_unread }} available in EVERY HTML template!
    return {'has_unread': has_unread}