from django.shortcuts import render
from blog_post.models import BlogPost

def questions(request):
    blogs = BlogPost.objects.all()
    context = {"blogs":blogs}

    return render(request, "forum/question_page.html", context)


def questions_list(request):
    blogs = BlogPost.objects.all()
    context = {"blogs":blogs}
    return render(request, "forum/all_question.html", context)
