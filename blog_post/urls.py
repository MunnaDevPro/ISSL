from django.urls import path

from .views import (
    home,
    blog_post_view,
    blog_details_view,
    update_blog_stat,
    blog_partial_view,
    sidebar_partial_view,
    category_post,
    create_blog
)


urlpatterns = [
    path("", home, name="homepage"),
    path("blogs/", blog_post_view, name="blogs"),
    path("category/blog/<slug:slug>/", blog_details_view, name="blog_details"),
    path("blog/partial/<slug:slug>/", blog_partial_view, name="blog_partial"),  # HTMX partial
    path("sidebar/partial/", sidebar_partial_view, name="sidebar_partial"),  # HTMX sidebar partial
    path('category/<slug:slug>/', category_post, name='category_post'),
    path(
        "update/<slug:slug>/<str:stat_type>/",
        update_blog_stat,
        name="update_blog_stat",
    ),

    path("blogs/create_blog/" , create_blog , name="create_blog"),

]
