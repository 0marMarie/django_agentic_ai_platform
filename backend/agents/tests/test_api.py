"""
Tests for REST API endpoints
"""
import pytest
from rest_framework.test import APIClient
from rest_framework import status
from agents.models import Agent, ChatSession, Message


@pytest.fixture
def api_client():
    """Fixture for API client"""
    return APIClient()


@pytest.fixture
def sample_agent():
    """Fixture for a sample agent"""
    return Agent.objects.create(
        name="Test Agent",
        prompt="You are a helpful assistant."
    )


@pytest.fixture
def sample_session(sample_agent):
    """Fixture for a sample chat session"""
    return ChatSession.objects.create(
        agent=sample_agent,
        title="Test Session"
    )


@pytest.mark.django_db
class TestAgentAPI:
    """Tests for Agent API endpoints"""
    
    def test_list_agents(self, api_client):
        """Test listing agents"""
        Agent.objects.create(name="Agent 1", prompt="Prompt 1")
        Agent.objects.create(name="Agent 2", prompt="Prompt 2")
        
        response = api_client.get('/api/agents/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 2
    
    def test_create_agent(self, api_client):
        """Test creating an agent"""
        data = {
            'name': 'New Agent',
            'prompt': 'You are a helpful assistant.'
        }
        
        response = api_client.post('/api/agents/', data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['name'] == 'New Agent'
        assert Agent.objects.count() == 1
    
    def test_get_agent(self, api_client, sample_agent):
        """Test retrieving a specific agent"""
        response = api_client.get(f'/api/agents/{sample_agent.id}/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == sample_agent.name
    
    def test_update_agent(self, api_client, sample_agent):
        """Test updating an agent"""
        data = {
            'name': 'Updated Agent',
            'prompt': 'Updated prompt'
        }
        
        response = api_client.put(
            f'/api/agents/{sample_agent.id}/',
            data,
            format='json'
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Updated Agent'
        
        sample_agent.refresh_from_db()
        assert sample_agent.name == 'Updated Agent'
    
    def test_partial_update_agent(self, api_client, sample_agent):
        """Test partially updating an agent"""
        data = {'name': 'Partially Updated'}
        
        response = api_client.patch(
            f'/api/agents/{sample_agent.id}/',
            data,
            format='json'
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['name'] == 'Partially Updated'
    
    def test_delete_agent(self, api_client, sample_agent):
        """Test deleting an agent"""
        response = api_client.delete(f'/api/agents/{sample_agent.id}/')
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert Agent.objects.count() == 0


@pytest.mark.django_db
class TestChatSessionAPI:
    """Tests for ChatSession API endpoints"""
    
    def test_list_sessions(self, api_client, sample_session):
        """Test listing chat sessions"""
        response = api_client.get('/api/sessions/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
    
    def test_filter_sessions_by_agent(self, api_client, sample_agent):
        """Test filtering sessions by agent"""
        session1 = ChatSession.objects.create(agent=sample_agent)
        
        other_agent = Agent.objects.create(name="Other", prompt="Other")
        ChatSession.objects.create(agent=other_agent)
        
        response = api_client.get(f'/api/sessions/?agent={sample_agent.id}')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['id'] == str(session1.id)
    
    def test_create_session(self, api_client, sample_agent):
        """Test creating a chat session"""
        data = {
            'agent': str(sample_agent.id),
            'title': 'New Session'
        }
        
        response = api_client.post('/api/sessions/', data, format='json')
        
        assert response.status_code == status.HTTP_201_CREATED
        assert response.data['title'] == 'New Session'
        assert ChatSession.objects.count() == 1
    
    def test_get_session(self, api_client, sample_session):
        """Test retrieving a specific session"""
        response = api_client.get(f'/api/sessions/{sample_session.id}/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['id'] == str(sample_session.id)
        assert 'messages' in response.data
    
    def test_delete_session(self, api_client, sample_session):
        """Test deleting a session"""
        response = api_client.delete(f'/api/sessions/{sample_session.id}/')
        
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert ChatSession.objects.count() == 0


@pytest.mark.django_db
class TestMessageAPI:
    """Tests for Message API endpoints"""
    
    def test_list_messages(self, api_client, sample_session):
        """Test listing messages"""
        Message.objects.create(session=sample_session, role='user', content='Hello')
        Message.objects.create(session=sample_session, role='assistant', content='Hi')
        
        response = api_client.get('/api/messages/')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 2
    
    def test_filter_messages_by_session(self, api_client, sample_session, sample_agent):
        """Test filtering messages by session"""
        msg1 = Message.objects.create(session=sample_session, role='user', content='Hello')
        
        other_session = ChatSession.objects.create(agent=sample_agent)
        Message.objects.create(session=other_session, role='user', content='Other')
        
        response = api_client.get(f'/api/messages/?session={sample_session.id}')
        
        assert response.status_code == status.HTTP_200_OK
        assert len(response.data['results']) == 1
        assert response.data['results'][0]['id'] == str(msg1.id)
    
    def test_get_message(self, api_client, sample_session):
        """Test retrieving a specific message"""
        message = Message.objects.create(
            session=sample_session,
            role='user',
            content='Test message'
        )
        
        response = api_client.get(f'/api/messages/{message.id}/')
        
        assert response.status_code == status.HTTP_200_OK
        assert response.data['content'] == 'Test message'


@pytest.mark.django_db
class TestSendMessageAPI:
    """Tests for send_message endpoint"""
    
    def test_send_message_validation(self, api_client, sample_session):
        """Test message validation"""
        # Empty message
        response = api_client.post(
            f'/api/sessions/{sample_session.id}/send_message/',
            {'message': ''},
            format='json'
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_send_message_success(self, api_client, sample_session, monkeypatch):
        """Test successful message sending (mocked OpenAI)"""
        # Mock OpenAI response
        class MockCompletion:
            def __init__(self):
                self.success = True
                self.content = "Hello! How can I help you?"
        
        def mock_get_chat_completion(*args, **kwargs):
            return {
                'success': True,
                'content': 'Hello! How can I help you?',
                'usage': {'total_tokens': 50}
            }
        
        from agents.services import openai_service
        monkeypatch.setattr(
            openai_service.OpenAIService,
            'get_chat_completion',
            mock_get_chat_completion
        )
        
        response = api_client.post(
            f'/api/sessions/{sample_session.id}/send_message/',
            {'message': 'Hello'},
            format='json'
        )
        
        assert response.status_code == status.HTTP_200_OK
        assert 'user_message' in response.data
        assert 'assistant_message' in response.data
        assert response.data['user_message']['content'] == 'Hello'
        
        # Verify messages were saved
        assert Message.objects.count() == 2

