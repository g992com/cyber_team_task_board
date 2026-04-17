export type TaskStatus = 'todo' | 'doing' | 'blocked' | 'done' | 'conditional_approval'

export interface Task {
  id: string
  index: number
  owner_role: string
  phase_id: string | null
  status: TaskStatus
  payload: Record<string, any>
  markdown: string
  blocker: string | null
  result_links: string[]
  claimed_by: string | null
  is_review_task: boolean
  parent_task_id: string | null
  is_stale: boolean
  payload_updated_at: string
  markdown_updated_at: string
  created_at: string
  updated_at: string
}

export interface AuditLog {
  id: number
  who: string
  when: string
  action: string
  target: string | null
  params_summary: string | null
  result: string | null
  error: string | null
  duration_ms: number | null
}

export interface BoardSummary {
  total_tasks: number
  by_status: Record<string, number>
  by_role: Record<string, number>
  stale_cards: number
  doing_by_role: Record<string, number>
  pending_reviews: number
}
