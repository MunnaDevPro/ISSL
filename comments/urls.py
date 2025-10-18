from django.urls import path
from .views import (
    get_comments,
    post_comment,
    post_reply,
    
)

app_name = 'blog_post'

urlpatterns = [
    # Blog post details page, including comments
    path('<slug:slug>/', get_comments, name='detail'),

    # Endpoint to post a comment
    path('blog/<slug:slug>/comment/', post_comment, name='post_comment'),

    # Endpoint to post a reply to a comment
    path('comment/<int:comment_id>/reply/', post_reply, name='post_reply'),
]
