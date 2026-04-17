import axios from 'axios'
import type { Task, AuditLog, BoardSummary, TaskStatus } from './types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

export const taskApi = {
  listTasks: (params?: { role?: string; status?: TaskStatus; phase?: string }) =>
    api.get<Task[]>('/tasks', { params }),

  getTask: (taskId: string) =>
    api.get<Task>(`/tasks/${taskId}`),

  claimTask: (taskId: string, by: string) =>
    api.post<Task>('/tasks/claim', { task_id: taskId, by }),

  updateTask: (data: { task_id: string; status: TaskStatus; by: string; blocker?: string; add_result?: string }) =>
    api.post<Task>('/tasks/update', data),

  createTask: (data: { task_id: string; owner_role: string; by: string; phase_id?: string; payload: Record<string, any>; markdown: string; force?: boolean }) =>
    api.post<Task>('/tasks', data),

  getSummary: () =>
    api.get<BoardSummary>('/board/summary'),

  getAuditLogs: (params?: { skip?: number; limit?: number }) =>
    api.get<AuditLog[]>('/audit/logs', { params }),
}
