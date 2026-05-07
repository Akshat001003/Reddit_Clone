from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from posts.models import Post
from django.db.models import Q, Count
from .models import Follow,UserProfile,Message
from communities.models import Notification
from django.contrib.auth.decorators import login_required
from django.urls import reverse

def home_view(request):
    user_subreddits = []
    
    # 1. DEFAULT FEED (For Unauthenticated users & Brand new users)
    # Shows ONLY public communities. Excludes personal posts and private communities.
    posts = Post.objects.filter(
        subreddit__isnull=False,
        subreddit__community_type='public',
        is_approved=True
    ).order_by('-created_at')
    
    if request.user.is_authenticated:
        user_subreddits = request.user.joined_subreddits.all()
        followed_users = User.objects.filter(followers__follower=request.user)
        
        # 2. PERSONALIZED FEED (For Active users)
        # If the user has explicitly joined communities or followed users, switch to their custom feed!
        if user_subreddits.exists() or followed_users.exists():
            posts = Post.objects.filter(
                Q(subreddit__in=user_subreddits) | Q(author__in=followed_users),
                is_approved=True
            ).order_by('-created_at')
            
    context = {
        'user_subreddits': user_subreddits,
        'posts': posts,
    }
    return render(request, 'users/home.html', context)

def register_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
            return redirect('home')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        login(request, user)
        return redirect('home')
    
    return redirect('home')

def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('home')
            
    return redirect('home')

def logout_user(request):
    logout(request)
    return redirect('home')

def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    
    # STRICT FILTER: Only show approved posts, even to the author!
    user_posts = Post.objects.filter(author=profile_user, is_approved=True).order_by('-created_at')
    
    is_following = False
    if request.user.is_authenticated and request.user != profile_user:
        is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()
        
    follower_count = profile_user.followers.count()
    
    context = {
        'profile_user': profile_user,
        'posts': user_posts,
        'is_following': is_following,
        'follower_count': follower_count,
    }
    return render(request, 'users/profile.html', context)


@login_required(login_url='home')
def follow_user_view(request, username):
    target_user = get_object_or_404(User, username=username)
    
    if request.method == 'POST':
        follow_record = Follow.objects.filter(follower=request.user, following=target_user)
        
        if follow_record.exists():
            follow_record.delete()
        else:
            Follow.objects.create(follower=request.user, following=target_user)
            
            # 
            profile_url = reverse('profile', kwargs={'username': request.user.username})
            
            Notification.objects.create(
                recipient=target_user,
                sender=request.user,
                notification_type='friend_accept', 
                message=f"u/{request.user.username} started following you!",
                link=profile_url 
            )
            
    return redirect('profile', username=username)

@login_required(login_url='home')
def notifications_view(request):
    # Fetch ALL notifications
    all_notifs = list(Notification.objects.filter(recipient=request.user).order_by('-created_at'))
    
    # Mark as read
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'communities/notifications.html', {'notifications': all_notifs})

@login_required(login_url='home')
def update_avatar(request):
    if request.method == 'POST' and request.FILES.get('avatar'):
        # get_or_create ensures that if an older user doesn't have a profile yet, it makes one!
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        profile.avatar = request.FILES['avatar']
        profile.save()
        
    return redirect('profile', username=request.user.username)

@login_required(login_url='home')
def chat_view(request, username=None):
    # 1. Get all users you have sent messages to or received messages from
    sent_to = Message.objects.filter(sender=request.user).values_list('receiver', flat=True)
    received_from = Message.objects.filter(receiver=request.user).values_list('sender', flat=True)
    
    # 2. Get users you follow
    following_ids = User.objects.filter(followers__follower=request.user).values_list('id', flat=True)
    
    # Combine them all into one unique list of IDs
    all_sidebar_ids = set(list(sent_to) + list(received_from) + list(following_ids))
    
    # 3. Fetch these users and ANNOTATE them with their unread message count!
    sidebar_users = User.objects.filter(id__in=all_sidebar_ids).annotate(
        unread_count=Count(
            'sent_messages', 
            filter=Q(sent_messages__receiver=request.user, sent_messages__is_read=False)
        )
    ).order_by('-unread_count', 'username') # Puts people with unread messages at the top!

    # 4. Handle Search Query
    search_query = request.GET.get('q', '')
    search_results = []
    if search_query:
        search_results = User.objects.filter(username__icontains=search_query).exclude(id=request.user.id)

    # 5. Handle Active Chat
    active_chat_user = None
    chat_messages = []
    
    if username:
        active_chat_user = get_object_or_404(User, username=username)
        chat_messages = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=active_chat_user)) |
            (Q(sender=active_chat_user) & Q(receiver=request.user))
        ).order_by('created_at')
        
        # When you open the chat, mark all messages from this specific user as read!
        Message.objects.filter(sender=active_chat_user, receiver=request.user, is_read=False).update(is_read=True)

    context = {
        'sidebar_users': sidebar_users,
        'search_results': search_results,
        'active_chat_user': active_chat_user,
        'chat_messages': chat_messages,
        'search_query': search_query,
    }
    return render(request, 'users/chat.html', context)


@login_required(login_url='home')
def send_message(request, username):
    if request.method == 'POST':
        receiver = get_object_or_404(User, username=username)
        text = request.POST.get('text', '')
        media = request.FILES.get('media')

        if text or media:
            # Create the message
            Message.objects.create(sender=request.user, receiver=receiver, text=text, media=media)
            
            # Use reverse() to dynamically build the exact URL path!
            chat_url = reverse('chat_view', kwargs={'username': request.user.username})
            
            # Send Notification
            from communities.models import Notification
            Notification.objects.create(
                recipient=receiver,
                sender=request.user,
                notification_type='chat_message',
                message=f"New chat message from u/{request.user.username}",
                link=chat_url  # <-- This is the fixed line!
            )
            
    return redirect('chat_view', username=username)


@login_required(login_url='home')
def share_post(request, post_id):
    if request.method == 'POST':
        username = request.POST.get('username')
        post = get_object_or_404(Post, id=post_id)
        
        try:
            receiver = User.objects.get(username=username)
            
            # Don't let users share posts to themselves
            if receiver != request.user:
                # 1. Create the chat message with the post attached
                Message.objects.create(
                    sender=request.user,
                    receiver=receiver,
                    shared_post=post,
                    text=f"Check out this post: {post.title}"
                )
                
                # 2. Send the Notification linking to the sender's chat
                chat_url = reverse('chat_view', kwargs={'username': request.user.username})
                Notification.objects.create(
                    recipient=receiver,
                    sender=request.user,
                    notification_type='chat_message',
                    message=f"u/{request.user.username} shared a post with you",
                    link=chat_url
                )
        except User.DoesNotExist:
            # If they type a username that doesn't exist, just ignore it silently
            pass
            
    # Refresh the page they are currently on
    return redirect(request.META.get('HTTP_REFERER', 'home'))