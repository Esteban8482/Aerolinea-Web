from django.urls import path

from .views import MessageView, OptionsView, ResetView

urlpatterns = [
    path("options/", OptionsView.as_view()),
    path("message/", MessageView.as_view()),
    path("reset/", ResetView.as_view()),
]
