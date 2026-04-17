import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { taskApi } from '../api'

export default function CreateTaskPage() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    task_id: '',
    owner_role: 'full-stack-developer',
    by: 'system',
    phase_id: 'phase-1',
    title: '',
    description: '',
    markdown: '',
    force: false,
  })
  const [error, setError] = useState('')
  const [creating, setCreating] = useState(false)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    try {
      setCreating(true)
      setError('')

      await taskApi.createTask({
        task_id: form.task_id,
        owner_role: form.owner_role,
        by: form.by,
        phase_id: form.phase_id,
        payload: {
          title: form.title,
          description: form.description,
        },
        markdown: form.markdown,
        force: form.force,
      })

      navigate('/')
    } catch (e: any) {
      setError(e.response?.data?.detail || e.message)
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-6">创建任务</h1>

      {error && (
        <div className="mb-4 p-3 bg-red-100 text-red-700 rounded">{error}</div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Task ID</label>
          <input
            type="text"
            required
            value={form.task_id}
            onChange={e => setForm({ ...form, task_id: e.target.value })}
            className="w-full px-3 py-2 border rounded"
            placeholder="task-001"
          />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium mb-1">Owner Role</label>
            <input
              type="text"
              required
              value={form.owner_role}
              onChange={e => setForm({ ...form, owner_role: e.target.value })}
              className="w-full px-3 py-2 border rounded"
            />
          </div>
          <div>
            <label className="block text-sm font-medium mb-1">By (操作者)</label>
            <input
              type="text"
              required
              value={form.by}
              onChange={e => setForm({ ...form, by: e.target.value })}
              className="w-full px-3 py-2 border rounded"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Phase ID</label>
          <input
            type="text"
            value={form.phase_id}
            onChange={e => setForm({ ...form, phase_id: e.target.value })}
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Payload - Title</label>
          <input
            type="text"
            required
            value={form.title}
            onChange={e => setForm({ ...form, title: e.target.value })}
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Payload - Description</label>
          <textarea
            required
            rows={3}
            value={form.description}
            onChange={e => setForm({ ...form, description: e.target.value })}
            className="w-full px-3 py-2 border rounded"
          />
        </div>

        <div>
          <label className="block text-sm font-medium mb-1">Markdown 卡片内容</label>
          <textarea
            required
            rows={6}
            value={form.markdown}
            onChange={e => setForm({ ...form, markdown: e.target.value })}
            className="w-full px-3 py-2 border rounded font-mono text-sm"
            placeholder="# 任务标题&#10;&#10;## 描述&#10;详细描述..."
          />
        </div>

        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="force"
            checked={form.force}
            onChange={e => setForm({ ...form, force: e.target.checked })}
            className="w-4 h-4"
          />
          <label htmlFor="force" className="text-sm">强制覆盖（如已存在）</label>
        </div>

        <button
          type="submit"
          disabled={creating}
          className="w-full px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
        >
          {creating ? '创建中...' : '创建任务'}
        </button>
      </form>
    </div>
  )
}
