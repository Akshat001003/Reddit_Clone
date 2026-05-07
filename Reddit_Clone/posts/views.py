from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from communities.models import Subreddit, Notification
from django.contrib.auth.models import User
from .models import Post, Comment
from django.urls import reverse
from django.contrib import messages

@login_required(login_url='home')
def create_post_view(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        post_type = request.POST.get('post_type')
        subreddit_id = request.POST.get('subreddit_id')

        new_post = Post(
            author=request.user,
            title=title,
            post_type=post_type,
        )

        if subreddit_id:
            subreddit = get_object_or_404(Subreddit, id=subreddit_id)
            new_post.subreddit = subreddit
            
            if subreddit.community_type == 'private':
                if request.user == subreddit.creator:
                    new_post.is_approved = True
                else:
                    new_post.is_approved = False
        else:
            pass 

        if post_type == 'text':
            new_post.body = request.POST.get('body')
        elif post_type == 'link':
            new_post.link_url = request.POST.get('link_url')
        elif post_type == 'media':
            new_post.media = request.FILES.get('media')

        new_post.save()

        # SEND NOTIFICATION IF POST IS PENDING - WITH REVERSE URL
        if not getattr(new_post, 'is_approved', True):
            post_url = reverse('post_detail', args=[new_post.id])
            Notification.objects.create(
                recipient=new_post.subreddit.creator,
                sender=request.user,
                notification_type='post_approval',
                message=f"u/{request.user.username} submitted a post for approval in r/{new_post.subreddit.name}",
                link=post_url,
                related_post_id=new_post.id        
            )

        return redirect('profile', username=request.user.username)
        
    user_subreddits = request.user.joined_subreddits.all()
    preselected_subreddit = None
    subreddit_id_from_url = request.GET.get('subreddit')
    
    if subreddit_id_from_url:
        try:
            preselected_subreddit = Subreddit.objects.get(id=subreddit_id_from_url)
        except (Subreddit.DoesNotExist, ValueError):
            pass

    context = {
        'user_subreddits': user_subreddits,
        'preselected_subreddit': preselected_subreddit,
    }
    return render(request, 'posts/create_post.html', context)

@login_required(login_url='home')
def delete_post_view(request, post_id):
    post_to_delete = get_object_or_404(Post, id=post_id, author=request.user)
    
    if request.method == 'POST':
        # KILL ZOMBIE NOTIFICATIONS BEFORE DELETION
        Notification.objects.filter(related_post_id=post_to_delete.id).delete()
        post_to_delete.delete()
        
    next_url = request.META.get('HTTP_REFERER', 'home')
    return redirect(next_url)

@login_required(login_url='home')
def mod_queue_view(request):
    pending_posts = Post.objects.filter(is_approved=False).order_by('created_at')
    return render(request, 'posts/mod_queue.html', {'pending_posts': pending_posts})

@login_required(login_url='home')
def approve_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        post.is_approved = True
        post.save()
        # KILL ZOMBIE NOTIFICATIONS
        Notification.objects.filter(related_post_id=post.id, notification_type='post_approval').delete()
    return redirect('mod_queue')

@login_required(login_url='home')
def reject_post_view(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.method == 'POST':
        # KILL ZOMBIE NOTIFICATIONS BEFORE DELETION
        Notification.objects.filter(related_post_id=post.id, notification_type='post_approval').delete()
        post.delete() 
    return redirect('mod_queue')

def search_view(request):
    query = request.GET.get('q', '')
    
    posts = []
    communities = []
    users = []
    
    if query:
        posts = Post.objects.filter(Q(title__icontains=query) | Q(body__icontains=query), is_approved=True).order_by('-created_at')
        communities = Subreddit.objects.filter(Q(name__icontains=query) | Q(description__icontains=query))
        users = User.objects.filter(username__icontains=query)
        
    context = {
        'query': query,
        'posts': posts,
        'communities': communities,
        'users': users,
    }
    return render(request, 'posts/search_results.html', context)

@login_required(login_url='home')
def vote_post(request, post_id, action):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        action_taken = None

        if action == 'upvote':
            if request.user in post.downvotes.all():
                post.downvotes.remove(request.user)
            
            if request.user in post.upvotes.all():
                post.upvotes.remove(request.user)
            else:
                post.upvotes.add(request.user)
                action_taken = 'upvoted'

        elif action == 'downvote':
            if request.user in post.upvotes.all():
                post.upvotes.remove(request.user)
            
            if request.user in post.downvotes.all():
                post.downvotes.remove(request.user)
            else:
                post.downvotes.add(request.user)
                action_taken = 'downvoted'

        if action_taken and request.user != post.author:
            post_url = reverse('post_detail', args=[post.id])
            
            Notification.objects.create(
                recipient=post.author,
                sender=request.user,
                notification_type='system',
                message=f"u/{request.user.username} {action_taken} your post: '{post.title}'",
                link=post_url 
            )
            
            if post.subreddit and request.user != post.subreddit.creator and post.author != post.subreddit.creator:
                sub_url = reverse('subreddit', args=[post.subreddit.name])
                Notification.objects.create(
                    recipient=post.subreddit.creator,
                    sender=request.user,
                    notification_type='system',
                    subreddit=post.subreddit,
                    message=f"u/{request.user.username} {action_taken} a post in r/{post.subreddit.name}",
                    link=sub_url 
                )

    next_url = request.META.get('HTTP_REFERER', 'home')
    return redirect(next_url)

def post_detail_view(request, post_id):
    try:
        # We try to find the post...
        post = Post.objects.get(id=post_id)
    except Post.DoesNotExist:
        # If the post was deleted (e.g., the community was deleted), catch the error!
        if request.user.is_authenticated:
            # Silently hunt down and destroy any dead notifications pointing to this missing post
            Notification.objects.filter(related_post_id=post_id).delete()
            Notification.objects.filter(recipient=request.user, link__icontains=f'/post/{post_id}/').delete()
            
        # Show a friendly alert and send them home safely instead of crashing
        messages.error(request, "This post or its community has been deleted.")
        return redirect('home')

    # If the post DOES exist, load it normally:
    comments = post.comments.filter(parent__isnull=True).order_by('-created_at')
    
    context = {
        'post': post,
        'comments': comments,
        'subreddit': post.subreddit
    }
    return render(request, 'posts/post_detail.html', context)
@login_required(login_url='home')
def add_comment(request, post_id):
    if request.method == 'POST':
        post = get_object_or_404(Post, id=post_id)
        body = request.POST.get('body')
        parent_id = request.POST.get('parent_id') 
        
        if body:
            parent_comment = None
            if parent_id:
                parent_comment = Comment.objects.get(id=parent_id)
                
            new_comment = Comment.objects.create(
                post=post,
                author=request.user,
                parent=parent_comment,
                body=body
            )
            
            post_url = reverse('post_detail', args=[post.id])
        
            if parent_comment and parent_comment.author != request.user:
                Notification.objects.create(
                    recipient=parent_comment.author,
                    sender=request.user,
                    notification_type='system',
                    message=f"u/{request.user.username} replied to your comment on '{post.title}'",
                    link=post_url
                )
            elif not parent_comment and post.author != request.user:
                Notification.objects.create(
                    recipient=post.author,
                    sender=request.user,
                    notification_type='system',
                    message=f"u/{request.user.username} commented on your post: '{post.title}'",
                    link=post_url
                )
                
    return redirect('post_detail', post_id=post_id)

@login_required(login_url='home')
def approve_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    
    if post.subreddit and request.user == post.subreddit.creator:
        post.is_approved = True
        post.save()
        
        Notification.objects.filter(related_post_id=post.id, notification_type='post_approval').delete()
        post_url = reverse('post_detail', args=[post.id])
        
        Notification.objects.create(
            recipient=post.author,
            sender=request.user,
            notification_type='system',
            message=f"Your post '{post.title}' in r/{post.subreddit.name} was approved!",
            link=post_url
        )
    return redirect('post_detail', post_id=post.id)

@login_required(login_url='home')
def reject_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    subreddit_name = post.subreddit.name
    
    if post.subreddit and request.user == post.subreddit.creator:
        Notification.objects.filter(related_post_id=post.id, notification_type='post_approval').delete()
        
        Notification.objects.create(
            recipient=post.author,
            sender=request.user,
            notification_type='system',
            message=f"Your post '{post.title}' in r/{post.subreddit.name} was declined by the admin."
        )
        post.delete() 
        
    return redirect('subreddit', subreddit_name=subreddit_name)

def popular_view(request):
    popular_posts = Post.objects.filter(
        subreddit__isnull=False,
        subreddit__community_type='public',
        is_approved=True
    ).annotate(
        upvote_count=Count('upvotes')
    ).order_by('-upvote_count', '-created_at') 
    
    context = {
        'posts': popular_posts,
    }
    return render(request, 'posts/popular.html', context)

def news_view(request):
    news_categories = ['News', 'Sports', 'Politics', 'Religion']
    
    news_posts = Post.objects.filter(
        subreddit__isnull=False,
        subreddit__community_type='public',
        is_approved=True,
        subreddit__category__name__in=news_categories
    ).order_by('-created_at') 
    
    context = {
        'posts': news_posts,
    }
    return render(request, 'posts/news.html', context)

@login_required(login_url='home')
def vote_comment(request, comment_id, action):
    if request.method == 'POST':
        comment = get_object_or_404(Comment, id=comment_id)
        action_taken = None

        if action == 'upvote':
            if request.user in comment.downvotes.all():
                comment.downvotes.remove(request.user)
            
            if request.user in comment.upvotes.all():
                comment.upvotes.remove(request.user)
            else:
                comment.upvotes.add(request.user)
                action_taken = 'upvoted'

        elif action == 'downvote':
            if request.user in comment.upvotes.all():
                comment.upvotes.remove(request.user)
            
            if request.user in comment.downvotes.all():
                comment.downvotes.remove(request.user)
            else:
                comment.downvotes.add(request.user)
                action_taken = 'downvoted'

        if action_taken and request.user != comment.author:
            post_url = reverse('post_detail', args=[comment.post.id])
            
            Notification.objects.create(
                recipient=comment.author,
                sender=request.user,
                notification_type='system',
                message=f"u/{request.user.username} {action_taken} your comment",
                link=post_url 
            )
            
            if request.user != comment.post.author and comment.author != comment.post.author:
                Notification.objects.create(
                    recipient=comment.post.author,
                    sender=request.user,
                    notification_type='system',
                    message=f"u/{request.user.username} {action_taken} a comment on your post: '{comment.post.title}'",
                    link=post_url 
                )
            
            if comment.post.subreddit and request.user != comment.post.subreddit.creator and comment.author != comment.post.subreddit.creator and comment.post.author != comment.post.subreddit.creator:
                sub_url = reverse('subreddit', args=[comment.post.subreddit.name])
                Notification.objects.create(
                    recipient=comment.post.subreddit.creator,
                    sender=request.user,
                    notification_type='system',
                    subreddit=comment.post.subreddit,
                    message=f"u/{request.user.username} {action_taken} a comment in r/{comment.post.subreddit.name}",
                    link=sub_url 
                )

    next_url = request.META.get('HTTP_REFERER', 'home')
    return redirect(next_url)