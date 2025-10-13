"""
Serializers for AI Agent Platform REST API
"""
from rest_framework import serializers
from .models import Agent, ChatSession, Message


class AgentSerializer(serializers.ModelSerializer):
    """Serializer for Agent model"""
    sessions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Agent
        fields = ['id', 'name', 'prompt', 'created_at', 'updated_at', 'sessions_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'sessions_count']
    
    def get_sessions_count(self, obj):
        return obj.sessions.count()


class MessageSerializer(serializers.ModelSerializer):
    """Serializer for Message model"""
    
    class Meta:
        model = Message
        fields = ['id', 'session', 'role', 'content', 'audio_file', 'is_voice_message', 'created_at']
        read_only_fields = ['id', 'created_at']


class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer for ChatSession model"""
    agent_name = serializers.CharField(source='agent.name', read_only=True)
    messages_count = serializers.SerializerMethodField()
    last_message = serializers.SerializerMethodField()
    display_title = serializers.SerializerMethodField()
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 
            'agent', 
            'agent_name',
            'title', 
            'display_title',
            'messages_count',
            'last_message',
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'agent_name', 'messages_count', 'last_message']
    
    def get_messages_count(self, obj):
        return obj.messages.count()
    
    def get_last_message(self, obj):
        last_msg = obj.messages.last()
        if last_msg:
            return {
                'content': last_msg.content[:100],
                'role': last_msg.role,
                'created_at': last_msg.created_at
            }
        return None
    
    def get_display_title(self, obj):
        return obj.get_title()


class ChatSessionDetailSerializer(ChatSessionSerializer):
    """Detailed serializer for ChatSession with all messages"""
    messages = MessageSerializer(many=True, read_only=True)
    
    class Meta(ChatSessionSerializer.Meta):
        fields = ChatSessionSerializer.Meta.fields + ['messages']


class SendMessageSerializer(serializers.Serializer):
    """Serializer for sending a message to an agent"""
    message = serializers.CharField(required=True, help_text="The message to send to the agent")
    
    def validate_message(self, value):
        if not value or not value.strip():
            raise serializers.ValidationError("Message cannot be empty")
        return value.strip()


class VoiceMessageSerializer(serializers.Serializer):
    """Serializer for voice message upload"""
    audio = serializers.FileField(
        required=True,
        help_text="Audio file (WAV, MP3, M4A, etc.)"
    )
    
    def validate_audio(self, value):
        # Check file size (max 25MB as per OpenAI limits)
        max_size = 25 * 1024 * 1024  # 25MB
        if value.size > max_size:
            raise serializers.ValidationError(
                f"Audio file too large. Maximum size is 25MB, got {value.size / (1024*1024):.2f}MB"
            )
        
        # Check file extension
        allowed_extensions = ['wav', 'mp3', 'm4a', 'ogg', 'webm', 'flac']
        ext = value.name.split('.')[-1].lower()
        if ext not in allowed_extensions:
            raise serializers.ValidationError(
                f"Unsupported audio format. Allowed: {', '.join(allowed_extensions)}"
            )
        
        return value


class VoiceResponseSerializer(serializers.Serializer):
    """Serializer for voice response"""
    transcribed_text = serializers.CharField(read_only=True)
    agent_response = serializers.CharField(read_only=True)
    audio_url = serializers.URLField(read_only=True)
    message_id = serializers.UUIDField(read_only=True)
    session_id = serializers.UUIDField(read_only=True)

