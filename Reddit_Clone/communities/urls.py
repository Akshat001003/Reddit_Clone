from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_subreddit, name='create_subreddit'),
    path('explore/', views.explore_communities, name='explore'),
    path('manage/', views.manage_communities, name='manage_communities'),
    path('notifications/', views.notifications_page, name='notifications_page'),
    path('request-join/<str:subreddit_name>/', views.request_join_subreddit, name='request_join'),
    path('handle-request/<int:notification_id>/<str:action>/', views.handle_join_request, name='handle_request'),
    path('r/<str:subreddit_name>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('r/<str:subreddit_name>/delete/', views.delete_subreddit, name='delete_subreddit'),
    path('r/<str:subreddit_name>/edit/', views.edit_subreddit, name='edit_subreddit'),
    path('<str:subreddit_name>/join/', views.toggle_join_subreddit, name='join_subreddit'),
    path('<str:subreddit_name>/', views.subreddit_view, name='subreddit'), 
]