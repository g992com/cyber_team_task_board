import axios from 'axios';
import { Task, AuditLog, BoardSummary, Policy, MCPResponse, TaskStatus } from './types';

const api = axios.create({
  baseURL: '',
});

export const taskApi = {
  list: async (params?: { role?: string; status?: string; phase?: string }): Promise<Task[]> => {
    const response = await api.get('/api/tasks', { params });
    return response.data.tasks;
  },

  get: async (taskId: string): Promise<Task> => {
    const response = await api.get(`/api/tasks/${taskId}`);
    return response.data;
  },

  create: async (data: {
    task_id: string;
    owner_role: string;
    by: string;
    phase_id?: string;
    payload: Record<string, any>;
    force?: boolean;
  }): Promise<Task> => {
    const response = await api.post('/api/tasks', data);
    return response.data;
  },

  claim: async (taskId: string, by: string): Promise<Task> => {
    const response = await api.post(`/api/tasks/${taskId}/claim`, null, { params: { by } });
    return response.data;
  },

  update: async (taskId: string, data: {
    status: TaskStatus;
    by: string;
    blocker?: string;
    add_result?: string;
  }): Promise<Task> => {
    const response = await api.patch(`/api/tasks/${taskId}`, null, { params: data });
    return response.data;
  },

  refresh: async (taskId: string): Promise<Task> => {
    const response = await api.post(`/api/tasks/${taskId}/refresh`);
    return response.data;
  },
};

export const boardApi = {
  summary: async (): Promise<BoardSummary> => {
    const response = await api.get('/api/board/summary');
    return response.data;
  },
};

export const policyApi = {
  get: async (): Promise<Policy> => {
    const response = await api.get('/api/policy');
    return response.data;
  },
};

export const auditApi = {
  list: async (params?: { target?: string; limit?: number }): Promise<AuditLog[]> => {
    const response = await api.get('/api/audit-logs', { params });
    return response.data.logs;
  },
};

export const mcpApi = {
  listTasks: async (params?: { role?: string; status?: string; phase?: string }): Promise<MCPResponse<Task[]>> => {
    const response = await api.get('/mcp/list_tasks', { params });
    return response.data;
  },

  getTaskDetail: async (taskId: string): Promise<MCPResponse<Task>> => {
    const response = await api.get('/mcp/get_task_detail', { params: { task_id: taskId } });
    return response.data;
  },

  claimTask: async (taskId: string, by: string): Promise<MCPResponse<Task>> => {
    const response = await api.post('/mcp/claim_task', { task_id: taskId, by });
    return response.data;
  },

  updateTask: async (data: {
    task_id: string;
    status: TaskStatus;
    by: string;
    blocker?: string;
    add_result?: string;
  }): Promise<MCPResponse<Task>> => {
    const response = await api.post('/mcp/update_task', data);
    return response.data;
  },

  createTask: async (data: {
    task_id: string;
    owner_role: string;
    by: string;
    phase_id?: string;
    payload: Record<string, any>;
    force?: boolean;
  }): Promise<MCPResponse<Task>> => {
    const response = await api.post('/mcp/create_task', data);
    return response.data;
  },

  getBoardSummary: async (): Promise<MCPResponse<BoardSummary>> => {
    const response = await api.get('/mcp/get_board_summary');
    return response.data;
  },

  getPolicy: async (): Promise<MCPResponse<Policy>> => {
    const response = await api.get('/mcp/get_policy');
    return response.data;
  },
};
