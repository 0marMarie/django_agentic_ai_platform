import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Layout,
  Input,
  Button,
  Avatar,
  Typography,
  Space,
  Spin,
  message,
  Upload,
  Modal,
  Tooltip,
} from 'antd';
import {
  SendOutlined,
  UserOutlined,
  RobotOutlined,
  ArrowLeftOutlined,
  AudioOutlined,
  LoadingOutlined,
  PauseCircleOutlined,
} from '@ant-design/icons';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkBreaks from 'remark-breaks';
import { sessionApi, messageApi } from '../../services/api';
import './ChatPage.css';

const { Header, Content, Footer } = Layout;
const { Title, Text } = Typography;
const { TextArea } = Input;

const ChatPage = () => {
  const { sessionId } = useParams();
  const navigate = useNavigate();
  
  const [session, setSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(true);
  const [sending, setSending] = useState(false);
  const [recording, setRecording] = useState(false);
  const [processingVoice, setProcessingVoice] = useState(false);
  const [playingAudioId, setPlayingAudioId] = useState(null);
  const [loadingAudioId, setLoadingAudioId] = useState(null);
  
  const messagesEndRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const currentAudioRef = useRef(null);

  // Load session on mount
  useEffect(() => {
    loadSession();
  }, [sessionId]);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const loadSession = async () => {
    try {
      setLoading(true);
      const response = await sessionApi.get(sessionId);
      setSession(response.data);
      setMessages(response.data.messages || []);
    } catch (error) {
      message.error('Failed to load session');
      console.error(error);
      navigate('/');
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || sending) return;

    const userMessage = inputValue.trim();
    setInputValue('');
    setSending(true);

    // Add user message to UI immediately
    const tempUserMessage = {
      id: Date.now(),
      role: 'user',
      content: userMessage,
      created_at: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMessage]);

    try {
      const response = await sessionApi.sendMessage(sessionId, userMessage);
      
      // Replace temp message and add assistant message
      setMessages((prev) => {
        const filtered = prev.filter((m) => m.id !== tempUserMessage.id);
        return [
          ...filtered,
          response.data.user_message,
          response.data.assistant_message,
        ];
      });
      
      message.success('Message sent');
    } catch (error) {
      message.error('Failed to send message');
      console.error(error);
      
      // Remove temp message on error
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMessage.id));
      setInputValue(userMessage);
    } finally {
      setSending(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await sendVoiceMessage(audioBlob);
        
        // Stop all tracks
        stream.getTracks().forEach((track) => track.stop());
      };

      mediaRecorderRef.current.start();
      setRecording(true);
      message.info('Recording... Click again to stop');
    } catch (error) {
      message.error('Failed to access microphone');
      console.error(error);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && recording) {
      mediaRecorderRef.current.stop();
      setRecording(false);
    }
  };

  const handleRecordClick = () => {
    if (recording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const sendVoiceMessage = async (audioBlob) => {
    setProcessingVoice(true);

    // Create audio file
    const audioFile = new File([audioBlob], 'voice_message.wav', {
      type: 'audio/wav',
    });

    // Add placeholder message
    const tempMessage = {
      id: Date.now(),
      role: 'user',
      content: 'Processing voice message...',
      created_at: new Date().toISOString(),
      is_voice_message: true,
    };
    setMessages((prev) => [...prev, tempMessage]);

    try {
      const response = await sessionApi.sendVoiceMessage(sessionId, audioFile);
      
      // Remove temp message and add real messages
      setMessages((prev) => {
        const filtered = prev.filter((m) => m.id !== tempMessage.id);
        return [
          ...filtered,
          {
            id: response.data.user_message_id,
            role: 'user',
            content: response.data.transcribed_text,
            created_at: new Date().toISOString(),
            is_voice_message: true,
          },
          {
            id: response.data.message_id,
            role: 'assistant',
            content: response.data.agent_response,
            created_at: new Date().toISOString(),
            is_voice_message: true,
            audio_url: response.data.audio_url,
          },
        ];
      });

      // Play audio response
      if (response.data.audio_url) {
        playAudio(response.data.audio_url, response.data.message_id);
      }

      message.success('Voice message processed');
    } catch (error) {
      message.error('Failed to process voice message');
      console.error(error);
      
      // Remove temp message
      setMessages((prev) => prev.filter((m) => m.id !== tempMessage.id));
    } finally {
      setProcessingVoice(false);
    }
  };

  const stopAudio = () => {
    if (currentAudioRef.current) {
      currentAudioRef.current.pause();
      currentAudioRef.current.currentTime = 0;
      currentAudioRef.current = null;
      setPlayingAudioId(null);
    }
  };

  const playAudio = (url, messageId) => {
    // Stop any currently playing audio
    stopAudio();

    const audio = new Audio(url);
    currentAudioRef.current = audio;
    setPlayingAudioId(messageId);

    audio.onended = () => {
      setPlayingAudioId(null);
      currentAudioRef.current = null;
    };

    audio.onerror = (error) => {
      console.error('Failed to play audio:', error);
      setPlayingAudioId(null);
      currentAudioRef.current = null;
      message.error('Failed to play audio');
    };

    audio.play().catch((error) => {
      console.error('Failed to play audio:', error);
      setPlayingAudioId(null);
      currentAudioRef.current = null;
      message.error('Failed to play audio');
    });
  };

  const handlePlayAudio = async (messageId, existingAudioUrl) => {
    // If already playing this message, stop it
    if (playingAudioId === messageId) {
      stopAudio();
      return;
    }

    // If audio already exists, just play it
    if (existingAudioUrl) {
      playAudio(existingAudioUrl, messageId);
      return;
    }

    // Otherwise, generate audio on-demand
    try {
      setLoadingAudioId(messageId);
      
      const response = await messageApi.generateAudio(messageId);
      
      // Update the message with audio URL
      setMessages((prev) =>
        prev.map((m) =>
          m.id === messageId ? { ...m, audio_url: response.data.audio_url } : m
        )
      );
      
      setLoadingAudioId(null);
      
      // Play the audio
      playAudio(response.data.audio_url, messageId);
    } catch (error) {
      setLoadingAudioId(null);
      message.error('Failed to generate audio');
      console.error('Error generating audio:', error);
    }
  };

  const renderMessage = (msg) => {
    const isUser = msg.role === 'user';
    const isAssistant = msg.role === 'assistant';
    const isLoading = loadingAudioId === msg.id;
    const isPlaying = playingAudioId === msg.id;

    // Determine which icon to show
    let audioIcon = <AudioOutlined />;
    let tooltipText = msg.audio_url ? "Play audio" : "Generate and play audio";
    
    if (isLoading) {
      audioIcon = <LoadingOutlined spin />;
      tooltipText = "Generating audio...";
    } else if (isPlaying) {
      audioIcon = <PauseCircleOutlined />;
      tooltipText = "Stop audio";
    }

    return (
      <div
        key={msg.id}
        className={`chat-message ${isUser ? 'user-message' : 'assistant-message'}`}
      >
        <div className="message-avatar">
          <Avatar
            size={36}
            icon={isUser ? <UserOutlined /> : <RobotOutlined />}
            style={{
              backgroundColor: isUser ? '#f5f5f5' : '#7c3aed',
              color: isUser ? '#595959' : 'white',
            }}
          />
        </div>
        <div className="message-content">
          <div className="message-header">
            <Space>
              <Text strong>{isUser ? 'You' : session?.agent_name || 'Agent'}</Text>
              {isAssistant && (
                <Tooltip title={tooltipText}>
                  <Button
                    type="text"
                    size="small"
                    icon={audioIcon}
                    onClick={() => handlePlayAudio(msg.id, msg.audio_url)}
                    className="audio-play-button"
                    disabled={isLoading}
                  />
                </Tooltip>
              )}
            </Space>
            <Text type="secondary" style={{ fontSize: 12 }}>
              {new Date(msg.created_at).toLocaleTimeString()}
            </Text>
          </div>
          <div className="message-text markdown-content">
            <ReactMarkdown
              remarkPlugins={[remarkGfm, remarkBreaks]}
              components={{
                a: ({ node, ...props }) => (
                  <a {...props} target="_blank" rel="noopener noreferrer" />
                ),
              }}
            >
              {msg.content}
            </ReactMarkdown>
          </div>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <Layout className="chat-page">
        <div className="loading-container">
          <Spin size="large" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout className="chat-page">
      <Header className="chat-header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginTop: '10px' }}>
          <Button
            type="text"
            icon={<ArrowLeftOutlined style={{ fontSize: 18 }} />}
            onClick={() => navigate('/')}
            style={{ 
              color: 'white',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center'
            }}
          />
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2px' }}>
            <Title level={4} style={{ margin: 0, color: 'white', lineHeight: 1.2 }}>
              {session?.agent_name || 'Chat'}
            </Title>
            <Text style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13, lineHeight: 1 }}>
              {messages.length} {messages.length === 1 ? 'message' : 'messages'}
            </Text>
          </div>
        </div>
      </Header>

      <Content className="chat-content">
        <div className="messages-container">
          {messages.length === 0 ? (
            <div className="empty-chat">
              <RobotOutlined style={{ fontSize: 72, color: '#cbd5e1' }} />
              <Text type="secondary" style={{ fontSize: 16, marginTop: 16, color: '#64748b' }}>
                Start a conversation with {session?.agent_name}
              </Text>
            </div>
          ) : (
            <>
              {messages.map(renderMessage)}
              {(sending || processingVoice) && (
                <div className="chat-message assistant-message">
                  <div className="message-avatar">
                    <Avatar
                      size={36}
                      icon={<LoadingOutlined />}
                      style={{ backgroundColor: '#7c3aed', color: 'white' }}
                    />
                  </div>
                  <div className="message-content">
                    <Text type="secondary" style={{ color: '#64748b' }}>
                      {processingVoice ? 'Processing voice message...' : 'Thinking...'}
                    </Text>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </>
          )}
        </div>
      </Content>

      <Footer className="chat-footer">
        <div className="input-container">
          <Tooltip title={recording ? 'Stop recording' : 'Record voice message'}>
            <Button
              type={recording ? 'primary' : 'default'}
              danger={recording}
              icon={<AudioOutlined />}
              size="large"
              onClick={handleRecordClick}
              disabled={sending || processingVoice}
              className="voice-button"
            />
          </Tooltip>
          
          <TextArea
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type a message or use voice..."
            autoSize={{ minRows: 1, maxRows: 4 }}
            disabled={sending || processingVoice || recording}
            className="message-input"
          />
          
          <Button
            type="primary"
            icon={<SendOutlined />}
            size="large"
            onClick={handleSendMessage}
            disabled={!inputValue.trim() || sending || processingVoice || recording}
            className="send-button"
          />
        </div>
      </Footer>
    </Layout>
  );
};

export default ChatPage;

