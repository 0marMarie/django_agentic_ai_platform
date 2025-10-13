"""
Tests for models
"""
import pytest
from django.utils import timezone
from agents.models import Agent, ChatSession, Message


@pytest.mark.django_db
class TestAgentModel:
    """Tests for Agent model"""
    
    def test_create_agent(self):
        """Test creating an agent"""
        agent = Agent.objects.create(
            name="Test Agent",
            prompt="You are a helpful assistant."
        )
        
        assert agent.id is not None
        assert agent.name == "Test Agent"
        assert agent.prompt == "You are a helpful assistant."
        assert agent.created_at is not None
        assert agent.updated_at is not None
    
    def test_agent_str(self):
        """Test agent string representation"""
        agent = Agent.objects.create(
            name="Test Agent",
            prompt="You are a helpful assistant."
        )
        
        assert str(agent) == "Test Agent"
    
    def test_agent_ordering(self):
        """Test that agents are ordered by creation date (newest first)"""
        agent1 = Agent.objects.create(name="Agent 1", prompt="Prompt 1")
        agent2 = Agent.objects.create(name="Agent 2", prompt="Prompt 2")
        
        agents = list(Agent.objects.all())
        assert agents[0] == agent2
        assert agents[1] == agent1


@pytest.mark.django_db
class TestChatSessionModel:
    """Tests for ChatSession model"""
    
    def test_create_session(self):
        """Test creating a chat session"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent, title="Test Session")
        
        assert session.id is not None
        assert session.agent == agent
        assert session.title == "Test Session"
        assert session.created_at is not None
    
    def test_session_str(self):
        """Test session string representation"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        
        assert agent.name in str(session)
    
    def test_get_title_with_custom_title(self):
        """Test get_title when title is set"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent, title="Custom Title")
        
        assert session.get_title() == "Custom Title"
    
    def test_get_title_from_first_message(self):
        """Test get_title generates from first user message"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        Message.objects.create(
            session=session,
            role='user',
            content='This is a very long message that should be truncated when used as title'
        )
        
        title = session.get_title()
        assert len(title) <= 53  # 50 chars + "..."
        assert title.startswith("This is a very long message")


@pytest.mark.django_db
class TestMessageModel:
    """Tests for Message model"""
    
    def test_create_message(self):
        """Test creating a message"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        message = Message.objects.create(
            session=session,
            role='user',
            content='Hello, world!'
        )
        
        assert message.id is not None
        assert message.session == session
        assert message.role == 'user'
        assert message.content == 'Hello, world!'
        assert message.is_voice_message is False
        assert message.created_at is not None
    
    def test_message_str(self):
        """Test message string representation"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        message = Message.objects.create(
            session=session,
            role='user',
            content='Hello!'
        )
        
        assert 'user' in str(message)
        assert 'Hello!' in str(message)
    
    def test_voice_message(self):
        """Test creating a voice message"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        message = Message.objects.create(
            session=session,
            role='user',
            content='Transcribed text',
            is_voice_message=True
        )
        
        assert message.is_voice_message is True
    
    def test_message_ordering(self):
        """Test that messages are ordered by creation time"""
        agent = Agent.objects.create(name="Test Agent", prompt="Test prompt")
        session = ChatSession.objects.create(agent=agent)
        msg1 = Message.objects.create(session=session, role='user', content='First')
        msg2 = Message.objects.create(session=session, role='assistant', content='Second')
        
        messages = list(session.messages.all())
        assert messages[0] == msg1
        assert messages[1] == msg2

