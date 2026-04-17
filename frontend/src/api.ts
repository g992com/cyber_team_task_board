import axios from 'axios';
import type { Task, AuditLog, BoardSummary, Policy, Alert } from './types';

const API_BASE = '/api';
const MCP_BASE = '/mcp/tools';

// REST API for Web UI
export const api = {
  // Tasks
  listTasks: (filters?: { role?: string; status?: string; phase?: string }) =>
    axios.get<Task[]>(`${API_BASE}/tasks`, { params: filters }).then(r => r.data),
  
  getTask: (taskId: string) =>
    axios.get<Task>(`${API_BASE}/tasks/${taskId}`).then(r => r.data),
  
  createTask: (data: {
    task_id: string;
    owner_role: string;
    phase?: string;
    payload: { title: string; description?: string; priority?: string; tags?: string[] };
    force?: boolean;
  }, by: string) =>
    axios.post<Task>(`${API_BASE}/tasks`, data, { params: { by } }).then(r => r.data),
  
  claimTask: (taskId: string, by: string) =>
    axios.post<Task>(`${API_BASE}/tasks/${taskId}/claim`, { by }).then(r => r.data),
  
  updateTask: (taskId: string, data: {
    status?: string;
    blocker?: string;
    add_result?: string;
    by: string;
  }) =>
    axios.patch<Task>(`${API_BASE}/tasks/${taskId}`, data).then(r => r.data),
  
  // Board
  getBoardSummary: () =>
    axios.get<BoardSummary>(`${API_BASE}/board/summary`).then(r => r.data),
  
  // Policy
  getPolicy: () =>
    axios.get<Policy>(`${API_BASE}/policy`).then(r => r.data),
  
  // Audit
  getAuditLogs: (filters?: { target_type?: string; target_id?: string; actor?: string; limit?: number }) =>
    axios.get<AuditLog[]>(`${API_BASE}/audit-logs`, { params: filters }).then(r => r.data),
  
  // Supervision
  getAlerts: () =>
    axios.get<{ alerts: Alert[]; summary: BoardSummary }>(`${API_BASE}/supervision/alerts`).then(r => r.data),
};

// MCP Tools API for AI Agents
export const mcp = {
  listTasks: (params?: { role?: string; status?: string; phase?: string }) =>
    axios.post(`${MCP_BASE}/list_tasks`, null, { params }).then(r => r.data),
  
  getTaskDetail: (taskId: string) =>
    axios.post(`${MCP_BASE}/get_task_detail`, null, { params: { task_id: taskId } }).then(r => r.data),
  
  claimTask: (taskId: string, by: string) =>
    axios.post(`${MCP_BASE}/claim_task`, null, { params: { task_id: taskId, by } }).then(r => r.data),
  
  updateTask: (params: {
    task_id: string;
    by: string;
    status?: string;
    blocker?: string;
    add_result?: string;
  }) =>
    axios.post(`${MCP_BASE}/update_task`, null, { params }).then(r => r.data),
  
  createTask: (params: {
    task_id: string;
    owner: string;
    by: string;
    phase?: string;
    payload?: any;
    force?: boolean;
  }) =>
    axios.post(`${MCP_BASE}/create_task`, null, { params }).then(r => r.data),
  
  getBoardSummary: () =>
    axios.post(`${MCP_BASE}/get_board_summary`).then(r => r.data),
  
  getPolicy: () =>
    axios.post(`${MCP_BASE}/get_policy`).then(r => r.data),
};
