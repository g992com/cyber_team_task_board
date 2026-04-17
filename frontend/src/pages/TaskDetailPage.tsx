import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import { taskApi } from '../api'
import type { Task, TaskStatus } from '../types'

const STATUSES: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval']

export default function TaskDetailPage() {
  const { taskId } = useParams<{ taskId: string }>()
  const navigate = useNavigate()
  const [task, setTask] = useState<Task | null>(null)
  const [actor, setActor] = useState('full-stack-developer')
  const [newStatus, setNewStatus] = useState<TaskStatus>('todo')
  const [blocker, setBlocker] = useState('')
  const [addResult, setAddResult] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionError, setActionError] = useState('')

  useEffect(() => {
    if (taskId) loadTask()
  }, [taskId])

  async function loadTask() {
    try {
      setLoading(true)
      const res = await taskApi.getTask(taskId!)
      setTask(res.data)
      setNewStatus(res.data.status)
    } catch (e: any) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  async function handleClaim() {
    try {
      setActionError('')
      await taskApi.claimTask(taskId!, actor)
      await loadTask()
    } catch (e: any) {
      setActionError(e.response?.data?.detail || e.message)
    }
  }

  async function handleUpdate() {
    try {
      setActionError('')
      await taskApi.updateTask({
        task_id: taskId!,
        status: newStatus,
        by: actor,
        blocker: blocker || undefined,
        add_result: addResult || undefined,
      })
      await loadTask()
      setBlocker('')
      setAddResult('')
    } catch (e: any) {
      setActionError(e.response?.data?.detail || e.message)
    }
  }

  if (loading) return <div className="p-8">加载中...</div>
  if (error) return <div className="p-8 text-red-600">{error}</div>
  if (!task) return <div className="p-8">任务不存在</div>

  return (
    <div className="max-w-5xl mx-auto px-4 py-6">
      <button onClick={() => navigate('/')} className="mb-4 text-blue-600 hover:underline">
        ← 返回看板
      </button>

      <h1 className="text-2xl font-bold mb-4">{task.payload.title} (#{task.index})</h1>
      
      {task.is_stale && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded">
          ⚠️ 卡片已陈旧！Payload 更新于 {new Date(task.payload_updated_at).toLocaleString()}，晚于 Markdown 更新时间 {new Date(task.markdown_updated_at).toLocaleString()}
        </div>
      )}

      {actionError && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded">{actionError}</div>
      )}

      <div className="grid grid-cols-2 gap-6">
        <div>
          <div className="bg-white p-4 rounded shadow mb-4">
            <h2 className="font-semibold mb-2">基本信息</h2>
            <div className="space-y-1 text-sm">
              <div><span className="text-gray-500">ID:</span> {task.id}</div>
              <div><span className="text-gray-500">所有者:</span> {task.owner_role}</div>
              <div><span className="text-gray-500">状态:</span> {task.status}</div>
              <div><span className="text-gray-500">阶段:</span> {task.phase_id || '-'}</div>
              <div><span className="text-gray-500">承接人:</span> {task.claimed_by || '-'}</div>
              <div><span className="text-gray-500">评审任务:</span> {task.is_review_task ? '是' : '否'}</div>
            </div>
          </div>

          {task.blocker && (
            <div className="bg-orange-50 p-4 rounded shadow mb-4 border-l-4 border-orange-500">
              <h2 className="font-semibold mb-2 text-orange-700">阻塞原因</h2>
              <p className="text-sm">{task.blocker}</p>
            </div>
          )}

          {task.result_links.length > 0 && (
            <div className="bg-green-50 p-4 rounded shadow mb-4">
              <h2 className="font-semibold mb-2 text-green-700">结果链接</h2>
              <ul className="text-sm space-y-1">
                {task.result_links.map((link, i) => (
                  <li key={i} className="break-all">• {link}</li>
                ))}
              </ul>
            </div>
          )}

          <div className="bg-white p-4 rounded shadow">
            <h2 className="font-semibold mb-3">操作</h2>
            <div className="mb-3">
              <label className="text-sm text-gray-600">操作者角色</label>
              <input
                type="text"
                value={actor}
                onChange={e => setActor(e.target.value)}
                className="w-full mt-1 px-3 py-2 border rounded"
              />
            </div>

            {task.status === 'todo' && task.owner_role === actor && (
              <button
                onClick={handleClaim}
                className="w-full mb-3 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
              >
                Claim 任务
              </button>
            )}

            <div className="mb-3">
              <label className="text-sm text-gray-600">更新状态</label>
              <select
                value={newStatus}
                onChange={e => setNewStatus(e.target.value as TaskStatus)}
                className="w-full mt-1 px-3 py-2 border rounded"
              >
                {STATUSES.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>

            <div className="mb-3">
              <label className="text-sm text-gray-600">阻塞原因（设为 blocked 必填）</label>
              <input
                type="text"
                value={blocker}
                onChange={e => setBlocker(e.target.value)}
                className="w-full mt-1 px-3 py-2 border rounded"
                placeholder="请说明阻塞原因..."
              />
            </div>

            <div className="mb-3">
              <label className="text-sm text-gray-600">添加结果链接</label>
              <input
                type="text"
                value={addResult}
                onChange={e => setAddResult(e.target.value)}
                className="w-full mt-1 px-3 py-2 border rounded"
                placeholder="添加结果链接..."
              />
            </div>

            <button
              onClick={handleUpdate}
              className="w-full px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
            >
              更新任务
            </button>
          </div>
        </div>

        <div>
          <div className="bg-white p-4 rounded shadow mb-4">
            <h2 className="font-semibold mb-2">Markdown 卡片</h2>
            <div className="prose prose-sm max-w-none">
              <ReactMarkdown>{task.markdown}</ReactMarkdown>
            </div>
          </div>

          <div className="bg-white p-4 rounded shadow">
            <h2 className="font-semibold mb-2">Payload (JSON)</h2>
            <pre className="text-xs bg-gray-100 p-3 rounded overflow-x-auto">
              {JSON.stringify(task.payload, null, 2)}
            </pre>
          </div>
        </div>
      </div>
    </div>
  )
}
