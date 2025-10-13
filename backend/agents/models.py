"""
Database models for AI Agent Platform
"""
from django.db import models
from django.utils import timezone
import uuid


class Agent(models.Model):
    """
    AI Agent model - represents an AI agent with a name and system prompt
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, help_text="Name of the AI agent")
    prompt = models.TextField(help_text="System message/prompt that defines the agent's behavior")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return self.name


class ChatSession(models.Model):
    """
    Chat Session model - represents a conversation session with an agent
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    agent = models.ForeignKey(
        Agent, 
        on_delete=models.CASCADE, 
        related_name='sessions',
        help_text="The AI agent for this session"
    )
    title = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Optional title for the session"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
        
    def __str__(self):
        return f"{self.agent.name} - Session {self.id}"
    
    def get_title(self):
        """Get session title or generate one from first message"""
        if self.title:
            return self.title
        first_message = self.messages.filter(role='user').first()
        if first_message:
            return first_message.content[:50] + ('...' if len(first_message.content) > 50 else '')
        return f"Session {self.created_at.strftime('%Y-%m-%d %H:%M')}"


class Message(models.Model):
    """
    Message model - represents a single message in a chat session
    """
    ROLE_CHOICES = [
        ('system', 'System'),
        ('user', 'User'),
        ('assistant', 'Assistant'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages',
        help_text="The chat session this message belongs to"
    )
    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        help_text="Role of the message sender"
    )
    content = models.TextField(help_text="Message content/text")
    
    # Audio-related fields for voice messages
    audio_file = models.FileField(
        upload_to='audio/%Y/%m/%d/',
        null=True,
        blank=True,
        help_text="Audio file for voice messages"
    )
    is_voice_message = models.BooleanField(
        default=False,
        help_text="Whether this message was generated from voice input"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['created_at']
        
    def __str__(self):
        return f"{self.role}: {self.content[:50]}"

