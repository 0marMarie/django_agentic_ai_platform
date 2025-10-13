"""
Views for AI Agent Platform REST API
"""
import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.core.files.base import ContentFile
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

from .models import Agent, ChatSession, Message
from .serializers import (
    AgentSerializer,
    ChatSessionSerializer,
    ChatSessionDetailSerializer,
    MessageSerializer,
    SendMessageSerializer,
    VoiceMessageSerializer,
    VoiceResponseSerializer
)
from .services.openai_service import get_openai_service
from .services.voice_service import get_voice_service

logger = logging.getLogger(__name__)


class AgentViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing AI agents
    
    Allows creating, updating, listing, and retrieving agents
    """
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    
    @extend_schema(
        summary="List all agents",
        description="Get a list of all AI agents",
        responses={200: AgentSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create a new agent",
        description="Create a new AI agent with a name and system prompt",
        request=AgentSerializer,
        responses={201: AgentSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get agent details",
        description="Retrieve details of a specific agent",
        responses={200: AgentSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update agent",
        description="Update an existing agent's name and/or prompt",
        request=AgentSerializer,
        responses={200: AgentSerializer}
    )
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Partially update agent",
        description="Partially update an agent (name or prompt)",
        request=AgentSerializer,
        responses={200: AgentSerializer}
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete agent",
        description="Delete an agent and all associated sessions and messages",
        responses={204: None}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class ChatSessionViewSet(viewsets.ModelViewSet):
    """
    API endpoint for managing chat sessions
    
    Allows creating, listing, and retrieving chat sessions
    """
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ChatSessionDetailSerializer
        return ChatSessionSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        agent_id = self.request.query_params.get('agent', None)
        if agent_id:
            queryset = queryset.filter(agent_id=agent_id)
        return queryset
    
    @extend_schema(
        summary="List chat sessions",
        description="Get a list of all chat sessions, optionally filtered by agent",
        parameters=[
            OpenApiParameter(
                name='agent',
                type=str,
                location=OpenApiParameter.QUERY,
                description='Filter sessions by agent ID',
                required=False
            )
        ],
        responses={200: ChatSessionSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create a new chat session",
        description="Create a new chat session for an agent",
        request=ChatSessionSerializer,
        responses={201: ChatSessionSerializer}
    )
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get session details",
        description="Retrieve details of a specific chat session with all messages",
        responses={200: ChatSessionDetailSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete session",
        description="Delete a chat session and all associated messages",
        responses={204: None}
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)
    
    @extend_schema(
        summary="Send a text message",
        description="Send a text message to the agent in this session and get a response",
        request=SendMessageSerializer,
        responses={
            200: OpenApiResponse(
                description="Message sent successfully, returns user message and agent response"
            ),
            400: OpenApiResponse(description="Invalid message"),
            404: OpenApiResponse(description="Session not found")
        }
    )
    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        """
        Send a text message to the agent and get a response
        """
        session = self.get_object()
        serializer = SendMessageSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        user_message_text = serializer.validated_data['message']
        
        try:
            # Save user message
            user_message = Message.objects.create(
                session=session,
                role='user',
                content=user_message_text
            )
            
            # Get conversation history
            conversation_history = []
            for msg in session.messages.all():
                conversation_history.append({
                    'role': msg.role,
                    'content': msg.content
                })
            
            # Get OpenAI service
            openai_service = get_openai_service()
            
            # Prepare messages for API
            messages = openai_service.prepare_messages_for_api(
                system_prompt=session.agent.prompt,
                conversation_history=conversation_history
            )
            
            # Get completion from OpenAI
            completion = openai_service.get_chat_completion(messages)
            
            if not completion['success']:
                return Response(
                    {'error': completion['error']},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            # Save assistant message
            assistant_message = Message.objects.create(
                session=session,
                role='assistant',
                content=completion['content']
            )
            
            # Return both messages
            return Response({
                'user_message': MessageSerializer(user_message).data,
                'assistant_message': MessageSerializer(assistant_message).data,
                'usage': completion.get('usage', {})
            })
            
        except Exception as e:
            logger.error(f"Error in send_message: {e}")
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @extend_schema(
        summary="Send a voice message",
        description="Send a voice message (audio file) to the agent. "
                    "The audio will be transcribed, processed, and a voice response will be returned.",
        request=VoiceMessageSerializer,
        responses={
            200: VoiceResponseSerializer,
            400: OpenApiResponse(description="Invalid audio file"),
            404: OpenApiResponse(description="Session not found")
        }
    )
    @action(detail=True, methods=['post'])
    def send_voice_message(self, request, pk=None):
        """
        Send a voice message to the agent
        
        Process flow:
        1. Receive audio file
        2. Transcribe to text (STT)
        3. Get agent response
        4. Convert response to speech (TTS)
        5. Return audio response
        """
        session = self.get_object()
        serializer = VoiceMessageSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        audio_file = serializer.validated_data['audio']
        
        try:
            # Get voice service
            voice_service = get_voice_service()
            
            # Step 1: Transcribe audio to text
            logger.info(f"Transcribing audio for session {session.id}")
            audio_data = audio_file.read()
            stt_result = voice_service.speech_to_text(audio_data)
            
            if not stt_result['success']:
                return Response(
                    {'error': f"Speech-to-text failed: {stt_result['error']}"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            transcribed_text = stt_result['text']
            logger.info(f"Transcribed text: {transcribed_text}")
            
            # Step 2: Save user message with audio
            user_message = Message.objects.create(
                session=session,
                role='user',
                content=transcribed_text,
                is_voice_message=True
            )
            
            # Save audio file
            user_message.audio_file.save(
                f'user_message_{user_message.id}.wav',
                ContentFile(audio_data)
            )
            
            # Step 3: Get conversation history and agent response
            conversation_history = []
            for msg in session.messages.all():
                conversation_history.append({
                    'role': msg.role,
                    'content': msg.content
                })
            
            # Get OpenAI service
            openai_service = get_openai_service()
            
            # Prepare messages for API
            messages = openai_service.prepare_messages_for_api(
                system_prompt=session.agent.prompt,
                conversation_history=conversation_history
            )
            
            # Get completion from OpenAI
            completion = openai_service.get_chat_completion(messages)
            
            if not completion['success']:
                return Response(
                    {'error': completion['error']},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            agent_response_text = completion['content']
            logger.info(f"Agent response: {agent_response_text}")
            
            # Step 4: Convert response to speech
            tts_result = voice_service.text_to_speech(agent_response_text)
            
            if not tts_result['success']:
                # Still save the text response even if TTS fails
                assistant_message = Message.objects.create(
                    session=session,
                    role='assistant',
                    content=agent_response_text,
                    is_voice_message=False
                )
                return Response(
                    {
                        'error': f"Text-to-speech failed: {tts_result['error']}",
                        'transcribed_text': transcribed_text,
                        'agent_response': agent_response_text,
                        'message_id': str(assistant_message.id)
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            # Step 5: Save assistant message with audio
            assistant_message = Message.objects.create(
                session=session,
                role='assistant',
                content=agent_response_text,
                is_voice_message=True
            )
            
            # Save audio file
            assistant_message.audio_file.save(
                f'assistant_message_{assistant_message.id}.mp3',
                ContentFile(tts_result['audio_data'])
            )
            
            # Return response
            audio_url = request.build_absolute_uri(assistant_message.audio_file.url)
            
            return Response({
                'transcribed_text': transcribed_text,
                'agent_response': agent_response_text,
                'audio_url': audio_url,
                'message_id': str(assistant_message.id),
                'session_id': str(session.id),
                'user_message_id': str(user_message.id)
            })
            
        except Exception as e:
            logger.error(f"Error in send_voice_message: {e}", exc_info=True)
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MessageViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint for viewing messages
    
    Read-only endpoint for listing and retrieving messages
    """
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    
    def get_queryset(self):
        queryset = super().get_queryset()
        session_id = self.request.query_params.get('session', None)
        if session_id:
            queryset = queryset.filter(session_id=session_id)
        return queryset
    
    @extend_schema(
        summary="List messages",
        description="Get a list of messages, optionally filtered by session",
        parameters=[
            OpenApiParameter(
                name='session',
                type=str,
                location=OpenApiParameter.QUERY,
                description='Filter messages by session ID',
                required=False
            )
        ],
        responses={200: MessageSerializer(many=True)}
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Get message details",
        description="Retrieve details of a specific message",
        responses={200: MessageSerializer}
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Generate audio for message",
        description="Generate TTS audio for a message on-demand (like ChatGPT)",
        responses={
            200: OpenApiResponse(description="Audio generated successfully"),
            404: OpenApiResponse(description="Message not found")
        }
    )
    @action(detail=True, methods=['post'])
    def generate_audio(self, request, pk=None):
        """
        Generate TTS audio for any message on-demand
        """
        message_obj = self.get_object()
        
        # Only generate audio for assistant messages
        if message_obj.role != 'assistant':
            return Response(
                {'error': 'Audio can only be generated for assistant messages'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Check if audio already exists
            if message_obj.audio_file:
                audio_url = request.build_absolute_uri(message_obj.audio_file.url)
                return Response({
                    'audio_url': audio_url,
                    'cached': True
                })
            
            # Generate TTS
            voice_service = get_voice_service()
            tts_result = voice_service.text_to_speech(message_obj.content)
            
            if not tts_result['success']:
                return Response(
                    {'error': tts_result['error']},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
            
            # Save audio file
            message_obj.audio_file.save(
                f'tts_message_{message_obj.id}.mp3',
                ContentFile(tts_result['audio_data'])
            )
            message_obj.save()
            
            audio_url = request.build_absolute_uri(message_obj.audio_file.url)
            
            return Response({
                'audio_url': audio_url,
                'cached': False
            })
            
        except Exception as e:
            logger.error(f"Error generating audio: {e}", exc_info=True)
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

