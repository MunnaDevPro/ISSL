from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Comment, Reply
from blog_post.models import BlogPost
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

# View to get comments for a specific blog post
def get_comments(request, slug):
    blog = BlogPost.objects.get(slug=slug)
    comments = blog.comments.all()
    
    context = {
        'blog': blog,
        'comments': comments,
    }
    return render(request, 'components/blogs/blog_right_partial.html', context)

# View to handle posting a comment
@login_required
def post_comment(request, slug):
    blog = BlogPost.objects.get(slug=slug)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content.is_valid():
            comment = Comment.objects.create(
                post=blog,
                user=request.user,
                content=content
            )
            return JsonResponse({
                'status': 'success',
                'comment_id': comment.id,
                'content': comment.content,
                'user': comment.user.first_name,
                'created_at': comment.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        else:
            return JsonResponse({'status': 'error', 'message': 'Comment content cannot be empty.'})

    return redirect('blog_partial', slug=slug)

# View to handle posting a reply to a comment
@login_required
@csrf_exempt
def post_reply(request, comment_id):
    comment = Comment.objects.get(id=comment_id)

    if request.method == 'POST':
        content = request.POST.get('content')
        if content:
            reply = Reply.objects.create(
                comment=comment,
                user=request.user,
                content=content
            )
            return JsonResponse({
                'status': 'success',
                'reply_id': reply.id,
                'content': reply.content,
                'user': reply.user.first_name,
                'created_at': reply.created_at.strftime('%Y-%m-%d %H:%M:%S')
            })
        else:
            return JsonResponse({'status': 'error', 'message': 'Reply content cannot be empty.'})

    return redirect('blog_partial', slug=comment.post.slug)
