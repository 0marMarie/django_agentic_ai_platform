/**
 * API Service for AI Agent Platform
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// Agent APIs
export const agentApi = {
  list: () => api.get('/agents/'),
  create: (data) => api.post('/agents/', data),
  get: (id) => api.get(`/agents/${id}/`),
  update: (id, data) => api.put(`/agents/${id}/`, data),
  partialUpdate: (id, data) => api.patch(`/agents/${id}/`, data),
  delete: (id) => api.delete(`/agents/${id}/`),
};

// Chat Session APIs
export const sessionApi = {
  list: (agentId = null) => {
    const params = agentId ? { agent: agentId } : {};
    return api.get('/sessions/', { params });
  },
  create: (data) => api.post('/sessions/', data),
  get: (id) => api.get(`/sessions/${id}/`),
  delete: (id) => api.delete(`/sessions/${id}/`),
  sendMessage: (id, message) => api.post(`/sessions/${id}/send_message/`, { message }),
  sendVoiceMessage: (id, audioFile) => {
    const formData = new FormData();
    formData.append('audio', audioFile);
    return api.post(`/sessions/${id}/send_voice_message/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
};

// Message APIs
export const messageApi = {
  list: (sessionId = null) => {
    const params = sessionId ? { session: sessionId } : {};
    return api.get('/messages/', { params });
  },
  get: (id) => api.get(`/messages/${id}/`),
  generateAudio: (id) => api.post(`/messages/${id}/generate_audio/`),
};

export default api;

