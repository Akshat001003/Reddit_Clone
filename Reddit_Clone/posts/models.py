from django.db import models
from django.contrib.auth.models import User
from communities.models import Subreddit 
import os

class Post(models.Model):
    POST_TYPES = (
        ('text', 'Text'),
        ('media', 'Image/Video'),
        ('link', 'Link'),
    )

    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    subreddit = models.ForeignKey(Subreddit, on_delete=models.CASCADE, related_name='posts', null=True, blank=True)
    
    title = models.CharField(max_length=300)
    post_type = models.CharField(max_length=10, choices=POST_TYPES, default='text')
    
    body = models.TextField(blank=True, null=True)
    link_url = models.URLField(blank=True, null=True)
    media = models.FileField(upload_to='post_media/', blank=True, null=True)
    
    upvotes = models.ManyToManyField(User, related_name='upvoted_posts', blank=True)
    downvotes = models.ManyToManyField(User, related_name='downvoted_posts', blank=True)
    
    is_approved = models.BooleanField(default=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def score(self):
        return self.upvotes.count()

    def __str__(self):
        return f"{self.title} by {self.author.username}"

    # NEW: This is the missing property! It checks if the media file is a video.
    @property
    def is_video(self):
        if self.media:
            ext = os.path.splitext(self.media.name)[1].lower()
            return ext in ['.mp4', '.mov', '.webm', '.ogg']
        return False

class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    # NEW: Voting fields for comments
    upvotes = models.ManyToManyField(User, related_name='upvoted_comments', blank=True)
    downvotes = models.ManyToManyField(User, related_name='downvoted_comments', blank=True)

    @property
    def is_parent(self):
        return self.parent is None

    # NEW: Calculate the comment score dynamically
    @property
    def score(self):
        return self.upvotes.count()

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"