from django.urls import path

from .views import ConversationDetailView, ConversationMessagesView, ConversationsView

urlpatterns = [
    path("conversations/", ConversationsView.as_view(), name="communications-conversations"),
    path(
        "conversations/<int:pk>/",
        ConversationDetailView.as_view(),
        name="communications-conversation-detail",
    ),
    path(
        "conversations/<int:pk>/messages/",
        ConversationMessagesView.as_view(),
        name="communications-conversation-messages",
    ),
]
