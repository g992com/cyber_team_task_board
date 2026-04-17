import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../api';
import type { Task, TaskStatus, BoardSummary, Alert } from '../types';
import './BoardPage.css';

const STATUS_COLUMNS: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval'];

const STATUS_LABELS: Record<TaskStatus, string> = {
  todo: 'To Do',
  doing: 'Doing',
  blocked: 'Blocked',
  done: 'Done',
  conditional_approval: 'Conditional Approval'
};

export default function BoardPage() {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [summary, setSummary] = useState<BoardSummary | null>(null);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    role: '',
    status: '',
    phase: ''
  });

  useEffect(() => {
    loadData();
  }, [filters]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [tasksData, summaryData, alertsData] = await Promise.all([
        api.listTasks(filters),
        api.getBoardSummary(),
        api.getAlerts()
      ]);
      setTasks(tasksData);
      setSummary(summaryData);
      setAlerts(alertsData.alerts);
    } catch (error) {
      console.error('Failed to load data:', error);
    } finally {
      setLoading(false);
    }
  };

  const getTasksByStatus = (status: TaskStatus) => {
    return tasks.filter(t => t.status === status);
  };

  const getStatusBadgeClass = (status: TaskStatus) => {
    return `badge badge-${status}`;
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  return (
    <div className="board-page">
      <h1>Task Board</h1>
      
      {alerts.length > 0 && (
        <div className="alerts-section">
          {alerts.map((alert, idx) => (
            <div key={idx} className={`alert alert-${alert.type}`}>
              <strong>Alert:</strong> {alert.message}
            </div>
          ))}
        </div>
      )}

      {summary && (
        <div className="summary-section card">
          <h3>Summary</h3>
          <div className="summary-stats">
            <div className="stat">
              <span className="stat-value">{summary.total_tasks}</span>
              <span className="stat-label">Total Tasks</span>
            </div>
            {Object.entries(summary.by_status).map(([status, count]) => (
              <div key={status} className="stat">
                <span className="stat-value">{count}</span>
                <span className="stat-label">{STATUS_LABELS[status as TaskStatus]}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="filters-section card">
        <h3>Filters</h3>
        <div className="filters">
          <div className="filter-group">
            <label>Role:</label>
            <input
              type="text"
              value={filters.role}
              onChange={(e) => setFilters({ ...filters, role: e.target.value })}
              placeholder="Filter by role"
            />
          </div>
          <div className="filter-group">
            <label>Status:</label>
            <select
              value={filters.status}
              onChange={(e) => setFilters({ ...filters, status: e.target.value })}
            >
              <option value="">All</option>
              {STATUS_COLUMNS.map(s => (
                <option key={s} value={s}>{STATUS_LABELS[s]}</option>
              ))}
            </select>
          </div>
          <div className="filter-group">
            <label>Phase:</label>
            <input
              type="text"
              value={filters.phase}
              onChange={(e) => setFilters({ ...filters, phase: e.target.value })}
              placeholder="Filter by phase"
            />
          </div>
          <button onClick={() => setFilters({ role: '', status: '', phase: '' })}>
            Clear Filters
          </button>
        </div>
      </div>

      <div className="board-columns">
        {STATUS_COLUMNS.map(status => (
          <div key={status} className="board-column">
            <div className="column-header">
              <span className={getStatusBadgeClass(status)}>
                {STATUS_LABELS[status]}
              </span>
              <span className="task-count">
                {getTasksByStatus(status).length}
              </span>
            </div>
            <div className="column-content">
              {getTasksByStatus(status).map(task => (
                <Link
                  key={task.task_id}
                  to={`/task/${task.task_id}`}
                  className={`task-card ${task.is_stale ? 'stale' : ''}`}
                >
                  <div className="task-header">
                    <span className="task-id">{task.task_id}</span>
                    {task.is_stale && <span className="stale-badge">STALE</span>}
                  </div>
                  <h4 className="task-title">{task.payload.title}</h4>
                  <div className="task-meta">
                    <span className="task-role">{task.owner_role}</span>
                    {task.phase_id && <span className="task-phase">{task.phase_id}</span>}
                  </div>
                  {task.blocker && (
                    <div className="task-blocker">
                      Blocked: {task.blocker.substring(0, 50)}...
                    </div>
                  )}
                </Link>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
