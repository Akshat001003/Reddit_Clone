from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import SubredditForm
from .models import Subreddit, Category, Notification
from django.db.models import Q
from django.urls import reverse
from posts.models import Post
from .forms import SubredditEditForm

@login_required(login_url='home')
def create_subreddit(request):
    if request.method == 'POST':
        form = SubredditForm(request.POST)
        if form.is_valid():
            new_subreddit = form.save(commit=False)
            new_subreddit.creator = request.user
            new_subreddit.save() 
            
            # Automatically add the creator as the first member
            new_subreddit.members.add(request.user)
            
            # Instantly redirect to the new subreddit page
            return redirect('subreddit', subreddit_name=new_subreddit.name) 
    else:
        form = SubredditForm()

    return render(request, 'communities/create_subreddit.html', {'form': form})


def subreddit_view(request, subreddit_name):
    subreddit = get_object_or_404(Subreddit, name=subreddit_name)
    has_requested = False
    is_member = False

    if request.user.is_authenticated:
        is_member = request.user in subreddit.members.all()
        has_requested = Notification.objects.filter(
            notification_type='join_request', sender=request.user, subreddit=subreddit
        ).exists()

    is_locked = subreddit.community_type == 'private' and not is_member

    # --- NEW: Fetch only APPROVED posts for this specific community ---
    community_posts = Post.objects.filter(subreddit=subreddit, is_approved=True).order_by('-created_at')

    context = {
        'subreddit': subreddit,
        'is_locked': is_locked,
        'has_requested': has_requested,
        'is_member': is_member,
        'posts': community_posts, # <-- Pass the posts to the HTML!
    }
    return render(request, 'communities/subreddit.html', context)


@login_required(login_url='home')
def manage_communities(request):
    # NEW: Check the URL to see which tab the user clicked
    active_tab = request.GET.get('tab', 'all')
    
    # Always grab favorites so the stars know whether to be filled or empty
    favorited_subreddits = request.user.favorited_subreddits.all()
    
    if active_tab == 'favorites':
        # If they clicked favorites, ONLY show favorited communities in the main list
        user_subreddits = favorited_subreddits
    else:
        # Otherwise, show all joined communities
        user_subreddits = request.user.joined_subreddits.all()
    
    context = {
        'user_subreddits': user_subreddits,
        'favorited_subreddits': favorited_subreddits,
        'active_tab': active_tab, # Pass this to highlight the correct tab in HTML
    }
    return render(request, 'communities/manage.html', context)

@login_required(login_url='home')
def toggle_join_subreddit(request, subreddit_name):
    if request.method == 'POST':
        subreddit = get_object_or_404(Subreddit, name=subreddit_name)
        if request.user in subreddit.members.all():
            subreddit.members.remove(request.user)
        else:
            if subreddit.community_type == 'public':
                subreddit.members.add(request.user)
                if request.user != subreddit.creator:
                    Notification.objects.create(
                        recipient=subreddit.creator,
                        sender=request.user,
                        notification_type='system',
                        subreddit=subreddit,
                        message=f"u/{request.user.username} joined r/{subreddit.name}!",
                        link=reverse('subreddit', args=[subreddit.name]) # Redirect to community
                    ) 
            else:
                existing_request = Notification.objects.filter(
                    notification_type='join_request', sender=request.user, subreddit=subreddit
                ).first()
                if not existing_request:
                    Notification.objects.create(
                        recipient=subreddit.creator,
                        sender=request.user,
                        notification_type='join_request',
                        subreddit=subreddit,
                        message=f"New join request for r/{subreddit.name}",
                        link=reverse('notifications_page') # Redirect admin to this page to approve
                    )
    
    next_url = request.META.get('HTTP_REFERER', reverse('subreddit', args=[subreddit_name]))
    return redirect(next_url)

def explore_communities(request):
    # Base query: Show ALL subreddits
    all_subreddits = Subreddit.objects.all().order_by('-created_at')
    categories = Category.objects.all()
    
    # --- NEW: Catch the selected category from the URL ---
    selected_category = request.GET.get('category')
    
    if selected_category and selected_category != 'All':
        # Filter the database (Assumes your Subreddit model has a 'category' foreign key)
        all_subreddits = all_subreddits.filter(category__name=selected_category)
    
    user_subreddits = []
    requested_sub_ids = [] 

    if request.user.is_authenticated:
        user_subreddits = request.user.joined_subreddits.all()
        requested_sub_ids = Notification.objects.filter(
            notification_type='join_request', sender=request.user
        ).values_list('subreddit_id', flat=True)

    context = {
        'subreddits': all_subreddits,
        'categories': categories,
        'user_subreddits': user_subreddits,
        'requested_sub_ids': requested_sub_ids,
        'selected_category': selected_category or 'All', # Pass the active state to the UI
    }
    return render(request, 'communities/explore.html', context)

@login_required(login_url='home')
def notifications_page(request):
    # Grab all notifications, but convert them to a list immediately so they remember their "unread" state for the template
    user_notifications = list(Notification.objects.filter(recipient=request.user).order_by('-created_at'))
    
    # Now, find all unread notifications in the database and flip them to True
    Notification.objects.filter(recipient=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'communities/notifications.html', {'notifications': user_notifications})

@login_required(login_url='home')
def request_join_subreddit(request, subreddit_name):
    if request.method == 'POST':
        subreddit = get_object_or_404(Subreddit, name=subreddit_name)
        
        already_requested = Notification.objects.filter(
            notification_type='join_request', sender=request.user, subreddit=subreddit
        ).exists()
        
        if not already_requested and request.user not in subreddit.members.all():
            # Create the notification for the creator (admin)
            Notification.objects.create(
                recipient=subreddit.creator,
                sender=request.user,
                notification_type='join_request',
                subreddit=subreddit,
                message="New join request"
            )
    return redirect('subreddit', subreddit_name=subreddit.name)


@login_required(login_url='home')
def handle_join_request(request, notification_id, action):
    if request.method == 'POST':
        notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
        
        if action == 'approve':
            notification.subreddit.members.add(notification.sender)
            # Notify the user they were approved
            Notification.objects.create(
                recipient=notification.sender, 
                sender=request.user,           
                notification_type='request_approved',
                subreddit=notification.subreddit,
                message=f"Your request to join r/{notification.subreddit.name} was approved!",
                link=reverse('subreddit', args=[notification.subreddit.name]) # Redirect user to community
            )
            
        notification.delete()
    return redirect('notifications_page')


@login_required(login_url='home')
def toggle_favorite(request, subreddit_name):
    if request.method == 'POST':
        subreddit = get_object_or_404(Subreddit, name=subreddit_name)
        
        # Security check: Only allow users to favorite communities they have actually joined
        if request.user in subreddit.members.all():
            if request.user in subreddit.favorited_by.all():
                subreddit.favorited_by.remove(request.user)
            else:
                subreddit.favorited_by.add(request.user)
                
    # Redirect right back to the page they clicked the star on
    return redirect(request.META.get('HTTP_REFERER', 'manage_communities'))

@login_required(login_url='home')
def delete_subreddit(request, subreddit_name):
    subreddit = get_object_or_404(Subreddit, name=subreddit_name)
    
    # Strict Security Check: Only the creator can delete the community
    if request.user == subreddit.creator:
        if request.method == 'POST':
            subreddit.delete()
            return redirect('home') # Send them to the homepage after deletion
            
    # If a regular user somehow triggers this, just send them back to the community
    return redirect('subreddit', subreddit_name=subreddit_name)


@login_required(login_url='home')
def edit_subreddit(request, subreddit_name):
    subreddit = get_object_or_404(Subreddit, name=subreddit_name)
    
    # Strict Security: Only the creator can edit settings
    if request.user != subreddit.creator:
        return redirect('subreddit', subreddit_name=subreddit.name)
        
    if request.method == 'POST':
        # request.FILES is required to process the image uploads!
        form = SubredditEditForm(request.POST, request.FILES, instance=subreddit)
        if form.is_valid():
            form.save()
            return redirect('subreddit', subreddit_name=subreddit.name)
    else:
        form = SubredditEditForm(instance=subreddit)
        
    return render(request, 'communities/edit_subreddit.html', {'form': form, 'subreddit': subreddit})