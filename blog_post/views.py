from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.db.models import Count
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
from .models import BlogPost, Category, Review
from .models import BlogPost, BlogAdditionalImage, Category, Tag

from accounts.models import CustomUserModel

# Create your views here.


def home(request):
    """
    Home page view - handles both regular and HTMX requests
    """
    blogs = BlogPost.objects.filter(status="published")[:6]
    latest_blog = (
        BlogPost.objects.filter(status="published").order_by("-created_at").first()
    )

    # Get top 3 published blogs for carousel
    carousel_blogs = BlogPost.objects.filter(status="published").order_by(
        "-created_at"
    )[:3]

    top_users = CustomUserModel.objects.filter(is_verified=True).order_by(
        "-created_at"
    )[:3]

    # Sidebar content
    sidebar_blogs = (
        BlogPost.objects.filter(status="published")
        .select_related("category", "author")
        .order_by("-created_at")[:10]
    )
    popular_blogs = (
        BlogPost.objects.filter(status="published")
        .select_related("category", "author")
        .order_by("-views", "-likes")[:5]
    )

    context = {
        "blogs": blogs,
        "latest_blog": latest_blog,
        "top_users": top_users,
        "carousel_blogs": carousel_blogs,
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
    }

    # If HTMX request, return only content
    if request.headers.get("HX-Request"):
        return render(request, "components/home/home_page.html", context)

    # Regular request, return full page
    return render(request, "home.html", context)


def blog_post_view(request):
    """
    All blogs page view - handles both regular and HTMX requests
    """
    blogs = BlogPost.objects.filter(status="published").select_related(
        "category", "author"
    )
    categories = Category.objects.all()

    # Sidebar content
    sidebar_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-created_at")[:10]
    popular_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-views", "-likes")[:5]
    
    context = {
        "blogs": blogs,
        "category": categories,
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
    }

    if blogs.exists():
        # If HTMX request, return only content
        if request.headers.get("HX-Request"):
            return render(request, "components/blogs/blog_post_page.html", context)
        # Regular request, return full page
        return render(request, "components/blogs/all_blog_page.html", context)
    else:
        return render(request, "components/home/404.html")




def blog_details_view(request, slug):
    """
    Main blog details view - handles both regular and HTMX requests
    For SEO and direct access, returns full page
    For HTMX requests, redirects to partial view
    """
    # If this is an HTMX request, use the partial view instead
    if request.headers.get('HX-Request'):
        return blog_partial_view(request, slug)
    
    # For regular requests (SEO, direct access), return full page
    try:
        blog = BlogPost.objects.select_related("category", "author").prefetch_related(
            "reviews", "additional_images", "tags"
        ).get(slug=slug, status="published")
    except BlogPost.DoesNotExist:
        return render(request, "components/home/404.html")

    # Get related blogs from the same category
    category_blogs = BlogPost.objects.filter(
        category=blog.category, 
        status="published"
    ).exclude(slug=slug).select_related("category", "author")[:5]
    
    # Sidebar content
    sidebar_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-created_at")[:10]
    popular_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-views", "-likes")[:5]
    
    # All blogs for sidebar or other sections
    all_blogs = BlogPost.objects.filter(status="published").select_related(
        "category", "author"
    )[:10]

    # Split description for "Read More" functionality
    words = blog.description.split()
    first_50_words = " ".join(words[:50])
    remaining_words = " ".join(words[50:]) if len(words) > 50 else ""

    # Update view count
    blog.views += 1
    blog.save(update_fields=['views'])

    context = {
        "blog": blog,
        "all_blogs": all_blogs,
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
        "category_blogs": category_blogs,
        "first_50_words": first_50_words,
        "remaining_words": remaining_words,
        "is_htmx_request": False,  # Flag for regular page load
    }

    return render(request, "components/blog_details/blog_details_page.html", context)


def blog_partial_view(request, slug):
    """
    HTMX partial view for blog details - returns only content without navbar/footer
    """
    try:
        blog = BlogPost.objects.select_related("category", "author").prefetch_related(
            "reviews", "additional_images", "tags"
        ).get(slug=slug, status="published")
    except BlogPost.DoesNotExist:
        return render(request, "components/blog_details/blog_not_found_partial.html")
    
    # Get related blogs from the same category
    category_blogs = BlogPost.objects.filter(
        category=blog.category, 
        status="published"
    ).exclude(slug=slug)[:5]
    
    # Sidebar content for HTMX requests
    sidebar_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-created_at")[:10]
    popular_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-views", "-likes")[:5]
    
    # Split description for "Read More" functionality
    words = blog.description.split()
    first_50_words = " ".join(words[:50])
    remaining_words = " ".join(words[50:]) if len(words) > 50 else ""

    # Update view count (optional - you can remove if not needed)
    blog.views += 1
    blog.save(update_fields=['views'])

    context = {
        "blog": blog,
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
        "category_blogs": category_blogs,
        "first_50_words": first_50_words,
        "remaining_words": remaining_words,
        "is_htmx_request": True,  # Flag to indicate this is an HTMX partial
    }
    return render(request, "components/blog_details/blog_right_partial.html", context)


def sidebar_partial_view(request):
    """
    HTMX partial view for sidebar content
    """
    sidebar_blogs = (
        BlogPost.objects.filter(status="published")
        .select_related("category", "author")
        .order_by("-created_at")[:10]
    )
    popular_blogs = (
        BlogPost.objects.filter(status="published")
        .select_related("category", "author")
        .order_by("-views", "-likes")[:5]
    )

    context = {
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
    }

    return render(request, "components/sidebar/sidebar_partial.html", context)


def update_blog_stat(request, slug, stat_type):
    blog = get_object_or_404(BlogPost, slug=slug)

    if stat_type == "like":
        blog.likes += 1
    elif stat_type == "view":
        blog.views += 1
    elif stat_type == "share":
        blog.shares += 1

    blog.save()

    # return only the new number
    return HttpResponse(
        blog.likes
        if stat_type == "like"
        else blog.views if stat_type == "view" else blog.shares
    )

    # Blog details left item to right
    # def blog_details_partial(request, slug):
    blog = get_object_or_404(BlogPost, slug=slug)

    words = blog.description.split()
    first_50_words = " ".join(words[:50])
    remaining_words = " ".join(words[50:])

    context = {
        "blog": blog,
        "first_50_words": first_50_words,
        "remaining_words": remaining_words,
    }
    return render(
        request, "components/blogs/partials/blog_detail_partial.html", context
    )



def create_blog(request):
    # Check if it's an HTMX request
    if request.headers.get('HX-Request'):
        # Return only the content without base layout
        return render(request, "components/blogs/create_blog_content.html")
    
    # Return full page with base layout
    return render(request, "components/blogs/create_blog_page.html")




# Blog filter by category
def category_post(request, slug):
    category = get_object_or_404(Category, slug=slug)

    blogs = (
        BlogPost.objects.filter(category=category, status="published")
        .select_related("category")
        .prefetch_related("shares")
    )
    
    # Get sidebar content for HTMX requests
    sidebar_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-created_at")[:10]
    popular_blogs = BlogPost.objects.filter(status="published").select_related("category", "author").order_by("-views", "-likes")[:5]
    
    context = {
        "category": category,
        "blogs": blogs,
        "sidebar_blogs": sidebar_blogs,
        "popular_blogs": popular_blogs,
    }

    if blogs.exists():
        # If HTMX request, return only content
        if request.headers.get('HX-Request'):
            return render(request, "components/category/category_post_partial.html", context)
        
        # Regular request, return full page
        return render(request, "components/category/category_post.html", context)
    else:
        return render(request, "components/home/404.html")
