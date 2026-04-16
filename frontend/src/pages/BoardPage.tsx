import { useEffect, useState, useMemo } from 'react'
import { Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import { taskApi } from '../api'
import type { Task, TaskStatus, BoardSummary } from '../types'

const COLUMNS: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval']

const COLUMN_LABELS: Record<TaskStatus, string> = {
  todo: '待办',
  doing: '进行中',
  blocked: '阻塞',
  done: '已完成',
  conditional_approval: '条件通过',
}

const COLUMN_COLORS: Record<TaskStatus, string> = {
  todo: 'border-gray-400',
  doing: 'border-blue-500',
  blocked: 'border-orange-500',
  done: 'border-green-500',
  conditional_approval: 'border-purple-500',
}

export default function BoardPage() {
  const [tasks, setTasks] = useState<Task[]>([])
  const [summary, setSummary] = useState<BoardSummary | null>(null)
  const [filterRole, setFilterRole] = useState('')
  const [filterPhase, setFilterPhase] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    loadData()
  }, [filterRole, filterPhase])

  async function loadData() {
    try {
      const [tasksRes, summaryRes] = await Promise.all([
        taskApi.listTasks({
          role: filterRole || undefined,
          phase: filterPhase || undefined,
        }),
        taskApi.getSummary(),
      ])
      setTasks(tasksRes.data)
      setSummary(summaryRes.data)
    } catch (e: any) {
      setError(e.message)
    }
  }

  const alerts = useMemo(() => {
    if (!summary) return []
    const alerts: string[] = []
    
    const doingCount = summary.doing_by_role['full-stack-developer'] || 0
    if (doingCount > 1) {
      alerts.push(`⚠️ full-stack-developer 正在处理 ${doingCount} 个任务`)
    }
    
    if (summary.stale_cards > 0) {
      alerts.push(`⚠️ 存在 ${summary.stale_cards} 张陈旧卡片需要重新渲染`)
    }
    
    if (summary.pending_reviews > 0) {
      alerts.push(`ℹ️ 有 ${summary.pending_reviews} 个待评审任务`)
    }
    
    return alerts
  }, [summary])

  const groupedTasks = useMemo(() => {
    const groups: Record<TaskStatus, Task[]> = {
      todo: [],
      doing: [],
      blocked: [],
      done: [],
      conditional_approval: [],
    }
    tasks.forEach(task => groups[task.status].push(task))
    return groups
  }, [tasks])

  return (
    <div className="max-w-full px-4 py-6">
      <h1 className="text-2xl font-bold mb-4">任务看板</h1>

      {alerts.length > 0 && (
        <div className="mb-4 p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
          {alerts.map((alert, i) => (
            <div key={i} className="text-yellow-800">{alert}</div>
          ))}
        </div>
      )}

      {error && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded">{error}</div>
      )}

      <div className="mb-4 flex gap-4">
        <input
          type="text"
          placeholder="按角色过滤..."
          value={filterRole}
          onChange={e => setFilterRole(e.target.value)}
          className="px-3 py-2 border rounded"
        />
        <input
          type="text"
          placeholder="按阶段过滤..."
          value={filterPhase}
          onChange={e => setFilterPhase(e.target.value)}
          className="px-3 py-2 border rounded"
        />
        <button onClick={loadData} className="px-4 py-2 bg-blue-600 text-white rounded">
          刷新
        </button>
      </div>

      <div className="grid grid-cols-5 gap-4">
        {COLUMNS.map(status => (
          <div key={status} className="flex flex-col">
            <div className={`p-2 font-semibold border-b-4 ${COLUMN_COLORS[status]} bg-gray-50`}>
              {COLUMN_LABELS[status]} ({groupedTasks[status].length})
            </div>
            <div className="flex-1 space-y-2 mt-2">
              {groupedTasks[status].map(task => (
                <Link
                  key={task.id}
                  to={`/task/${task.id}`}
                  className="block p-3 bg-white rounded shadow hover:shadow-md border border-gray-200"
                >
                  {task.is_stale && (
                    <span className="text-xs bg-red-100 text-red-700 px-2 py-0.5 rounded">陈旧</span>
                  )}
                  {task.is_review_task && (
                    <span className="ml-1 text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded">评审</span>
                  )}
                  <div className="font-medium text-sm mt-1 truncate">
                    {task.payload.title || task.id}
                  </div>
                  <div className="text-xs text-gray-500 mt-1">
                    {task.owner_role} · #{task.index}
                  </div>
                </Link>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
