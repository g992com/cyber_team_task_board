import { useState, useEffect } from 'react';
import { api } from '../api';
import type { AuditLog } from '../types';
import './AuditPage.css';

export default function AuditPage() {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    target_type: '',
    target_id: '',
    actor: ''
  });

  useEffect(() => {
    loadLogs();
  }, [filters]);

  const loadLogs = async () => {
    try {
      setLoading(true);
      const data = await api.getAuditLogs({
        target_type: filters.target_type || undefined,
        target_id: filters.target_id || undefined,
        actor: filters.actor || undefined,
        limit: 100
      });
      setLogs(data);
    } catch (error) {
      console.error('Failed to load audit logs:', error);
    } finally {
      setLoading(false);
    }
  };

  const getResultClass = (result: string) => {
    return result === 'success' ? 'result-success' : 'result-error';
  };

  const formatParams = (params?: string) => {
    if (!params) return '-';
    try {
      const parsed = JSON.parse(params);
      return Object.entries(parsed)
        .map(([k, v]) => `${k}: ${JSON.stringify(v)}`)
        .join(', ');
    } catch {
      return params.substring(0, 100);
    }
  };

  if (loading) {
    return <div className="loading">Loading audit logs...</div>;
  }

  return (
    <div className="audit-page">
      <h1>Audit Logs</h1>

      <div className="filters-section card">
        <h3>Filters</h3>
        <div className="filters">
          <div className="filter-group">
            <label>Target Type:</label>
            <select
              value={filters.target_type}
              onChange={(e) => setFilters({ ...filters, target_type: e.target.value })}
            >
              <option value="">All</option>
              <option value="task">Task</option>
            </select>
          </div>
          <div className="filter-group">
            <label>Target ID:</label>
            <input
              type="text"
              value={filters.target_id}
              onChange={(e) => setFilters({ ...filters, target_id: e.target.value })}
              placeholder="Filter by target ID"
            />
          </div>
          <div className="filter-group">
            <label>Actor:</label>
            <input
              type="text"
              value={filters.actor}
              onChange={(e) => setFilters({ ...filters, actor: e.target.value })}
              placeholder="Filter by actor"
            />
          </div>
          <button onClick={() => setFilters({ target_type: '', target_id: '', actor: '' })}>
            Clear Filters
          </button>
        </div>
      </div>

      <div className="audit-table-container card">
        <table className="audit-table">
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Action</th>
              <th>Actor</th>
              <th>Target</th>
              <th>Target ID</th>
              <th>Params</th>
              <th>Result</th>
              <th>Error</th>
            </tr>
          </thead>
          <tbody>
            {logs.length === 0 ? (
              <tr>
                <td colSpan={8} className="no-data">No audit logs found</td>
              </tr>
            ) : (
              logs.map((log) => (
                <tr key={log.id} className={log.result === 'error' ? 'row-error' : ''}>
                  <td>{new Date(log.timestamp).toLocaleString()}</td>
                  <td>
                    <span className="action-badge">{log.action}</span>
                  </td>
                  <td>{log.actor}</td>
                  <td>{log.target_type}</td>
                  <td>
                    <code className="target-id">{log.target_id}</code>
                  </td>
                  <td className="params-cell" title={log.params_summary || ''}>
                    {formatParams(log.params_summary)}
                  </td>
                  <td>
                    <span className={`result-badge ${getResultClass(log.result)}`}>
                      {log.result}
                    </span>
                  </td>
                  <td className="error-cell">
                    {log.error_message ? (
                      <span className="error-message" title={log.error_message}>
                        {log.error_message.substring(0, 50)}...
                      </span>
                    ) : (
                      '-'
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
