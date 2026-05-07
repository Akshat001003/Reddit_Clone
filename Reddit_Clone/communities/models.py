from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name
    
    class Meta:
        verbose_name_plural = "Categories"

class Subreddit(models.Model):
    name = models.CharField(max_length=50, unique=True) 
    display_name = models.CharField(max_length=100) 
    description = models.TextField()
    
    # NEW FIELD: Public vs Private
    TYPE_CHOICES = [('public', 'Public'), ('private', 'Private')]
    community_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='public')
    
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='subreddits')
    
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='subreddits')
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_subreddits')
    members = models.ManyToManyField(User, related_name='joined_subreddits', blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    banner_image = models.ImageField(upload_to='subreddit_banners/', blank=True, null=True)
    icon_image = models.ImageField(upload_to='subreddit_icons/', blank=True, null=True)

    favorited_by = models.ManyToManyField(User, related_name='favorited_subreddits', blank=True)

    icon = models.ImageField(upload_to='community_icons/', null=True, blank=True)
    banner = models.ImageField(upload_to='community_banners/', null=True, blank=True)

    def __str__(self):
        return f"r/{self.name}"
    

class Notification(models.Model):
    # The ultimate list of everything that can trigger a notification
    NOTIFICATION_TYPES = (
        ('join_request', 'Community Join Request'),
        ('request_approved', 'Join Request Approved'), # <-- NEW TYPE
        ('friend_request', 'Friend Request'),
        ('friend_accept', 'Friend Request Accepted'),
        ('new_post', 'New Post in Community'),
        ('new_message', 'New Direct Message'),
        ('system', 'System Alert'),
    )
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='sent_notifications')
    
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='system')
    message = models.CharField(max_length=255)
    
    # Optional: A URL to redirect the user to when they click the notification
    link = models.CharField(max_length=255, blank=True, null=True) 
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Keep this so we know which community a join request belongs to
    subreddit = models.ForeignKey(Subreddit, on_delete=models.CASCADE, null=True, blank=True)

    related_post_id = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.get_notification_type_display()} for {self.recipient.username}"