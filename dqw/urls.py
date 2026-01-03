from django.urls import path

from dqw import views


app_name = "dqw"
urlpatterns = [
    path("", views.index, name="index"),
    path("hello", views.hello, name="hello"),
]
