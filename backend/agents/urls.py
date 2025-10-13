"""
URL Configuration for Agents API
"""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AgentViewSet, ChatSessionViewSet, MessageViewSet

# Create router and register viewsets
router = DefaultRouter()
router.register(r'agents', AgentViewSet, basename='agent')
router.register(r'sessions', ChatSessionViewSet, basename='session')
router.register(r'messages', MessageViewSet, basename='message')

urlpatterns = [
    path('', include(router.urls)),
]

