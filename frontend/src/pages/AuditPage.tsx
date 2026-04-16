import { useEffect, useState } from 'react'
import { taskApi } from '../api'
import type { AuditLog } from '../types'

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadLogs()
  }, [])

  async function loadLogs() {
    try {
      setLoading(true)
      const res = await taskApi.getAuditLogs({ limit: 200 })
      setLogs(res.data)
    } catch (e) {
      console.error(e)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div className="p-8">加载中...</div>

  return (
    <div className="max-w-6xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-4">审计日志</h1>

      <div className="bg-white rounded shadow overflow-x-auto">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-2 text-left">时间</th>
              <th className="px-4 py-2 text-left">操作者</th>
              <th className="px-4 py-2 text-left">操作</th>
              <th className="px-4 py-2 text-left">目标</th>
              <th className="px-4 py-2 text-left">结果</th>
              <th className="px-4 py-2 text-left">耗时</th>
              <th className="px-4 py-2 text-left">错误</th>
            </tr>
          </thead>
          <tbody>
            {logs.map(log => (
              <tr key={log.id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-2 whitespace-nowrap">
                  {new Date(log.when).toLocaleString()}
                </td>
                <td className="px-4 py-2 font-mono text-xs">{log.who}</td>
                <td className="px-4 py-2">{log.action}</td>
                <td className="px-4 py-2 font-mono text-xs">{log.target || '-'}</td>
                <td className="px-4 py-2">
                  <span className={`px-2 py-0.5 rounded text-xs ${
                    log.result === 'success' 
                      ? 'bg-green-100 text-green-700' 
                      : 'bg-red-100 text-red-700'
                  }`}>
                    {log.result}
                  </span>
                </td>
                <td className="px-4 py-2">{log.duration_ms}ms</td>
                <td className="px-4 py-2 text-red-600 text-xs max-w-xs truncate" title={log.error || ''}>
                  {log.error || '-'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
