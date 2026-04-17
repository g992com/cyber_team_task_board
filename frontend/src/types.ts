export interface Task {
  id: number;
  task_id: string;
  owner_role: string;
  phase_id: string | null;
  status: TaskStatus;
  payload: Record<string, any>;
  markdown: string | null;
  blocker: string | null;
  result_links: string[] | null;
  payload_updated_at: string;
  markdown_updated_at: string | null;
  created_at: string;
  updated_at: string;
  created_by: string;
}

export type TaskStatus = 'todo' | 'doing' | 'blocked' | 'done' | 'conditional_approval';

export interface AuditLog {
  id: number;
  who: string;
  action: string;
  target: string;
  params_summary: string | null;
  result: string;
  error: string | null;
  created_at: string;
}

export interface BoardSummary {
  total_tasks: number;
  by_status: Record<string, number>;
  by_role: Record<string, number>;
  doing_count_by_role: Record<string, number>;
  stale_cards: string[];
  missing_rereview: string[];
  multiple_doing_warnings: string[];
}

export interface Policy {
  version: string;
  valid_statuses: string[];
  claim_rules: Record<string, any>;
  permission_rules: Record<string, any>;
  state_transitions: Record<string, string[]>;
}

export interface MCPResponse<T> {
  success: boolean;
  data: T | null;
  error: string | null;
  error_code: string | null;
}
