from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('user/<str:username>/', views.profile_view, name='profile'),
    path('user/<str:username>/follow/', views.follow_user_view, name='follow_user'), 
    path('notifications/', views.notifications_view, name='notifications_view'),
    path('update-avatar/', views.update_avatar, name='update_avatar'),
    path('chat/', views.chat_view, name='chat_index'),
    path('chat/<str:username>/', views.chat_view, name='chat_view'),
    path('chat/<str:username>/send/', views.send_message, name='send_message'),
    path('share/<int:post_id>/', views.share_post, name='share_post'),
]