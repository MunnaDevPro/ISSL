from django.urls import path
from forum.views import questions_list, questions


urlpatterns = [
    path("forum/all_question/",questions_list, name="questions_list"),
    path("forum/questions",questions, name="questions")

]