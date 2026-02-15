import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authAPI = {
  signup: (email: string, username: string, password: string) =>
    api.post('/api/auth/signup', { email, username, password }),
  login: (username: string, password: string) =>
    api.post('/api/auth/login', { username, password }),
  me: () => api.get('/api/auth/me'),
};

export const logsAPI = {
  ingest: (log: any) => api.post('/api/logs/ingest', log),
  getLogs: (params?: any) => api.get('/api/logs/', { params }),
  getLog: (id: number) => api.get(`/api/logs/${id}`),
  getAnalysis: (id: number) => api.get(`/api/logs/${id}/analysis`),
  getStats: (hours?: number) => api.get('/api/logs/stats/summary', { params: { hours } }),
};

export const chatAPI = {
  sendMessage: (message: any) => api.post('/api/chat/message', message),
  getConversation: (conversationId: string) =>
    api.get(`/api/chat/conversations/${conversationId}`),
  submitFeedback: (messageId: number, feedback: any) =>
    api.post(`/api/chat/feedback/${messageId}`, feedback),
};

export const metricsAPI = {
  createMetric: (metric: any) => api.post('/api/metrics/', metric),
  getMetrics: (params?: any) => api.get('/api/metrics/', { params }),
  getDashboard: () => api.get('/api/metrics/dashboard/overview'),
  getTimeseries: (params?: any) => api.get('/api/metrics/timeseries', { params }),
};

export const incidentsAPI = {
  getIncidents: (params?: any) => api.get('/api/incidents/', { params }),
  getStats: (hours?: number) => api.get('/api/incidents/stats/count', { params: { hours } }),
};

export default api;
