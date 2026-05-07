from django.urls import path
from . import views

urlpatterns = [
    # NEW: The Popular page route
    path('popular/', views.popular_view, name='popular'),
    
    path('submit/', views.create_post_view, name='create_post'),
    path('delete/<int:post_id>/', views.delete_post_view, name='delete_post'),
    path('mod-queue/', views.mod_queue_view, name='mod_queue'),
    path('mod-queue/approve/<int:post_id>/', views.approve_post_view, name='approve_post'),
    path('mod-queue/reject/<int:post_id>/', views.reject_post_view, name='reject_post'),
    path('search/', views.search_view, name='search'),
    path('post/<int:post_id>/approve/', views.approve_post, name='approve_post'),
    path('post/<int:post_id>/reject/', views.reject_post, name='reject_post'),
    path('post/<int:post_id>/vote/<str:action>/', views.vote_post, name='vote_post'),
    path('comment/<int:comment_id>/vote/<str:action>/', views.vote_comment, name='vote_comment'),
    path('post/<int:post_id>/', views.post_detail_view, name='post_detail'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('news/', views.news_view, name='news'),
]