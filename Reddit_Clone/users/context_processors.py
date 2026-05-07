from communities.models import Notification
from .models import Message

def notifications_processor(request):
    if request.user.is_authenticated:
        has_unread = Notification.objects.filter(recipient=request.user, is_read=False).exists()
        return {'has_unread': has_unread}
    
    return {'has_unread': False}

def unread_messages_count(request):
    if request.user.is_authenticated:
        # Count all messages where the current user is the receiver and hasn't read them
        count = Message.objects.filter(receiver=request.user, is_read=False).count()
        return {'unread_messages_count': count}
    return {'unread_messages_count': 0}