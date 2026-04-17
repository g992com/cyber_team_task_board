export type TaskStatus = 'todo' | 'doing' | 'blocked' | 'done' | 'conditional_approval';

export interface TaskPayload {
  title: string;
  description?: string;
  priority?: string;
  tags?: string[];
  custom_fields?: Record<string, any>;
}

export interface Task {
  task_id: string;
  owner_role: string;
  phase_id?: string;
  status: TaskStatus;
  payload: TaskPayload;
  markdown?: string;
  blocker?: string;
  result_links: string[];
  payload_updated_at: string;
  markdown_updated_at?: string;
  created_at: string;
  updated_at: string;
  claimed_by?: string;
  claimed_at?: string;
  is_stale: boolean;
}

export interface AuditLog {
  id: number;
  timestamp: string;
  action: string;
  actor: string;
  target_type: string;
  target_id: string;
  params_summary?: string;
  result: string;
  error_message?: string;
}

export interface BoardSummary {
  total_tasks: number;
  by_status: Record<string, number>;
  by_role: Record<string, number>;
  stale_tasks: number;
  doing_without_claim: number;
  full_stack_developer_doing_count: number;
}

export interface Policy {
  version: string;
  valid_statuses: string[];
  rules: Record<string, any>;
}

export interface Alert {
  type: 'warning' | 'error';
  message: string;
  code: string;
}
