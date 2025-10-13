import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Layout,
  Card,
  Button,
  List,
  Typography,
  Space,
  Modal,
  Form,
  Input,
  message,
  Spin,
  Empty,
  Tag,
  Dropdown,
  Popconfirm,
} from 'antd';
import {
  PlusOutlined,
  RobotOutlined,
  MessageOutlined,
  EditOutlined,
  DeleteOutlined,
  MoreOutlined,
} from '@ant-design/icons';
import { agentApi, sessionApi } from '../../services/api';
import './HomePage.css';

const { Header, Content, Sider } = Layout;
const { Title, Text, Paragraph } = Typography;
const { TextArea } = Input;

const HomePage = () => {
  const navigate = useNavigate();
  const [agents, setAgents] = useState([]);
  const [sessions, setSessions] = useState([]);
  const [selectedAgent, setSelectedAgent] = useState(null);
  const [loading, setLoading] = useState(true);
  const [agentModalVisible, setAgentModalVisible] = useState(false);
  const [editingAgent, setEditingAgent] = useState(null);
  const [form] = Form.useForm();

  // Load agents on mount
  useEffect(() => {
    loadAgents();
  }, []);

  // Load sessions when agent is selected
  useEffect(() => {
    if (selectedAgent) {
      loadSessions(selectedAgent.id);
    } else {
      setSessions([]);
    }
  }, [selectedAgent]);

  const loadAgents = async () => {
    try {
      setLoading(true);
      const response = await agentApi.list();
      const agentList = response.data.results || response.data;
      setAgents(agentList);
      
      if (agentList.length > 0 && !selectedAgent) {
        setSelectedAgent(agentList[0]);
      }
    } catch (error) {
      message.error('Failed to load agents');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const loadSessions = async (agentId) => {
    try {
      const response = await sessionApi.list(agentId);
      const sessionList = response.data.results || response.data;
      setSessions(sessionList);
    } catch (error) {
      message.error('Failed to load sessions');
      console.error(error);
    }
  };

  const handleCreateAgent = () => {
    setEditingAgent(null);
    form.resetFields();
    setAgentModalVisible(true);
  };

  const handleEditAgent = (agent) => {
    setEditingAgent(agent);
    form.setFieldsValue({
      name: agent.name,
      prompt: agent.prompt,
    });
    setAgentModalVisible(true);
  };

  const handleDeleteAgent = async (agentId) => {
    try {
      await agentApi.delete(agentId);
      message.success('Agent deleted successfully');
      
      if (selectedAgent?.id === agentId) {
        setSelectedAgent(null);
      }
      
      loadAgents();
    } catch (error) {
      message.error('Failed to delete agent');
      console.error(error);
    }
  };

  const handleAgentModalOk = async () => {
    try {
      const values = await form.validateFields();
      
      if (editingAgent) {
        await agentApi.update(editingAgent.id, values);
        message.success('Agent updated successfully');
      } else {
        await agentApi.create(values);
        message.success('Agent created successfully');
      }
      
      setAgentModalVisible(false);
      form.resetFields();
      loadAgents();
    } catch (error) {
      if (error.errorFields) {
        // Form validation error
        return;
      }
      message.error('Failed to save agent');
      console.error(error);
    }
  };

  const handleCreateSession = async () => {
    if (!selectedAgent) {
      message.warning('Please select an agent first');
      return;
    }

    try {
      const response = await sessionApi.create({
        agent: selectedAgent.id,
        title: '',
      });
      
      const newSession = response.data;
      message.success('New chat session created');
      navigate(`/chat/${newSession.id}`);
    } catch (error) {
      message.error('Failed to create session');
      console.error(error);
    }
  };

  const handleDeleteSession = async (sessionId) => {
    try {
      await sessionApi.delete(sessionId);
      message.success('Session deleted successfully');
      loadSessions(selectedAgent.id);
    } catch (error) {
      message.error('Failed to delete session');
      console.error(error);
    }
  };

  const getAgentMenuItems = (agent) => [
    {
      key: 'edit',
      icon: <EditOutlined />,
      label: 'Edit',
      onClick: () => handleEditAgent(agent),
    },
    {
      key: 'delete',
      icon: <DeleteOutlined />,
      label: 'Delete',
      danger: true,
      onClick: () => {
        Modal.confirm({
          title: 'Delete Agent',
          content: 'Are you sure you want to delete this agent? All associated sessions will be deleted.',
          okText: 'Delete',
          okType: 'danger',
          onOk: () => handleDeleteAgent(agent.id),
        });
      },
    },
  ];

  return (
    <Layout className="home-page">
      <Header className="home-header">
        <div className="header-content">
          <Space size="middle">
            <RobotOutlined style={{ fontSize: 28, color: 'white' }} />
            <Title level={3} style={{ margin: 0, color: 'white', fontWeight: 600, letterSpacing: '-0.02em' }}>
              AI Agent Platform
            </Title>
          </Space>
        </div>
      </Header>

      <Layout className="home-content-layout">
        <Sider width={300} className="agents-sidebar" theme="light">
          <div className="sidebar-header">
            <Title level={4}>Agents</Title>
            <Button
              type="primary"
              icon={<PlusOutlined />}
              onClick={handleCreateAgent}
            >
              New Agent
            </Button>
          </div>

          {loading ? (
            <div className="loading-container">
              <Spin />
            </div>
          ) : agents.length === 0 ? (
            <Empty
              description="No agents yet"
              style={{ marginTop: 50 }}
            >
              <Button type="primary" onClick={handleCreateAgent}>
                Create First Agent
              </Button>
            </Empty>
          ) : (
            <List
              className="agents-list"
              dataSource={agents}
              renderItem={(agent) => (
                <List.Item
                  className={`agent-item ${selectedAgent?.id === agent.id ? 'selected' : ''}`}
                  onClick={() => setSelectedAgent(agent)}
                  extra={
                    <Dropdown menu={{ items: getAgentMenuItems(agent) }} trigger={['click']}>
                      <Button type="text" icon={<MoreOutlined />} />
                    </Dropdown>
                  }
                >
                  <List.Item.Meta
                    avatar={<RobotOutlined style={{ fontSize: 26, color: '#7c3aed' }} />}
                    title={<span style={{ fontWeight: 600, color: '#1e293b' }}>{agent.name}</span>}
                    description={
                      <Paragraph ellipsis={{ rows: 2 }} style={{ margin: 0, color: '#64748b' }}>
                        {agent.prompt}
                      </Paragraph>
                    }
                  />
                </List.Item>
              )}
            />
          )}
        </Sider>

        <Content className="sessions-content">
          {selectedAgent ? (
            <>
              <div className="sessions-header">
                <div>
                  <Title level={4} style={{ color: '#1e293b', marginBottom: 4 }}>
                    {selectedAgent.name}
                  </Title>
                  <Text type="secondary" style={{ fontSize: 14 }}>
                    {sessions.length} {sessions.length === 1 ? 'session' : 'sessions'}
                  </Text>
                </div>
                <Button
                  type="primary"
                  size="large"
                  icon={<PlusOutlined />}
                  onClick={handleCreateSession}
                  style={{
                    height: 44,
                    paddingLeft: 24,
                    paddingRight: 24,
                    fontWeight: 500,
                    boxShadow: '0 4px 12px rgba(124, 58, 237, 0.25)'
                  }}
                >
                  New Chat
                </Button>
              </div>

              <div className="sessions-grid">
                {sessions.length === 0 ? (
                  <Empty
                    description="No chat sessions yet"
                    style={{ marginTop: 100 }}
                  >
                    <Button type="primary" size="large" onClick={handleCreateSession}>
                      Start First Chat
                    </Button>
                  </Empty>
                ) : (
                  sessions.map((session) => (
                    <Card
                      key={session.id}
                      className="session-card"
                      hoverable
                      onClick={() => navigate(`/chat/${session.id}`)}
                      actions={[
                        <MessageOutlined key="messages" />,
                        <Text key="count">{session.messages_count || 0} messages</Text>,
                        <Popconfirm
                          title="Delete this session?"
                          onConfirm={(e) => {
                            e.stopPropagation();
                            handleDeleteSession(session.id);
                          }}
                          okText="Delete"
                          okType="danger"
                          onCancel={(e) => e.stopPropagation()}
                        >
                          <Button
                            type="text"
                            danger
                            icon={<DeleteOutlined />}
                            onClick={(e) => e.stopPropagation()}
                          />
                        </Popconfirm>,
                      ]}
                    >
                      <Card.Meta
                        title={session.display_title || session.title || 'Untitled Session'}
                        description={
                          <Space direction="vertical" size="small" style={{ width: '100%' }}>
                            {session.last_message && (
                              <Paragraph ellipsis={{ rows: 2 }} style={{ margin: 0 }}>
                                {session.last_message.content}
                              </Paragraph>
                            )}
                            <Text type="secondary" style={{ fontSize: 12 }}>
                              {new Date(session.updated_at).toLocaleString()}
                            </Text>
                          </Space>
                        }
                      />
                    </Card>
                  ))
                )}
              </div>
            </>
          ) : (
            <Empty
              description="Select an agent to view sessions"
              style={{ marginTop: 150 }}
            />
          )}
        </Content>
      </Layout>

      {/* Agent Modal */}
      <Modal
        title={editingAgent ? 'Edit Agent' : 'Create New Agent'}
        open={agentModalVisible}
        onOk={handleAgentModalOk}
        onCancel={() => {
          setAgentModalVisible(false);
          form.resetFields();
        }}
        width={600}
        okText={editingAgent ? 'Update' : 'Create'}
      >
        <Form form={form} layout="vertical">
          <Form.Item
            label="Agent Name"
            name="name"
            rules={[{ required: true, message: 'Please enter agent name' }]}
          >
            <Input placeholder="e.g., Customer Support Agent" />
          </Form.Item>

          <Form.Item
            label="System Prompt"
            name="prompt"
            rules={[{ required: true, message: 'Please enter system prompt' }]}
          >
            <TextArea
              rows={6}
              placeholder="e.g., You are a helpful assistant that provides customer support..."
            />
          </Form.Item>
        </Form>
      </Modal>
    </Layout>
  );
};

export default HomePage;

