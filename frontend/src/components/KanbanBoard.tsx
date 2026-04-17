import React, { useState, useEffect } from 'react';
import { taskApi, boardApi } from '../api';
import { Task, TaskStatus, BoardSummary } from '../types';
import TaskDetailModal from './TaskDetailModal';

const STATUS_ORDER: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval'];

const STATUS_LABELS: Record<TaskStatus, string> = {
  todo: 'To Do',
  doing: 'Doing',
  blocked: 'Blocked',
  done: 'Done',
  conditional_approval: 'Conditional Approval',
};

const KanbanBoard: React.FC = () => {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [summary, setSummary] = useState<BoardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedTask, setSelectedTask] = useState<Task | null>(null);
  const [filters, setFilters] = useState({
    role: '',
    status: '',
    phase: '',
  });

  const fetchData = async () => {
    try {
      setLoading(true);
      const params: any = {};
      if (filters.role) params.role = filters.role;
      if (filters.status) params.status = filters.status;
      if (filters.phase) params.phase = filters.phase;

      const [tasksData, summaryData] = await Promise.all([
        taskApi.list(params),
        boardApi.summary(),
      ]);
      setTasks(tasksData);
      setSummary(summaryData);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [filters]);

  const handleTaskClick = (task: Task) => {
    setSelectedTask(task);
  };

  const handleTaskUpdate = () => {
    fetchData();
    setSelectedTask(null);
  };

  const getTasksByStatus = (status: TaskStatus) => {
    return tasks.filter((t) => t.status === status);
  };

  const uniqueRoles = [...new Set(tasks.map((t) => t.owner_role))];
  const uniquePhases = [...new Set(tasks.filter((t) => t.phase_id).map((t) => t.phase_id))];

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  return (
    <div>
      <h1>Task Board</h1>

      {summary && (summary.stale_cards.length > 0 || summary.missing_rereview.length > 0 || summary.multiple_doing_warnings.length > 0) && (
        <div className="alert alert-warning">
          <strong>Warnings:</strong>
          {summary.stale_cards.map((id) => (
            <div key={id} className="warning-item">Stale card: {id}</div>
          ))}
          {summary.missing_rereview.map((id) => (
            <div key={id} className="warning-item">Missing re-review for: {id}</div>
          ))}
          {summary.multiple_doing_warnings.map((msg, i) => (
            <div key={i} className="warning-item">{msg}</div>
          ))}
        </div>
      )}

      <div className="filter-bar">
        <select
          value={filters.role}
          onChange={(e) => setFilters({ ...filters, role: e.target.value })}
        >
          <option value="">All Roles</option>
          {uniqueRoles.map((role) => (
            <option key={role} value={role}>
              {role}
            </option>
          ))}
        </select>

        <select
          value={filters.status}
          onChange={(e) => setFilters({ ...filters, status: e.target.value })}
        >
          <option value="">All Statuses</option>
          {STATUS_ORDER.map((status) => (
            <option key={status} value={status}>
              {STATUS_LABELS[status]}
            </option>
          ))}
        </select>

        <select
          value={filters.phase}
          onChange={(e) => setFilters({ ...filters, phase: e.target.value })}
        >
          <option value="">All Phases</option>
          {uniquePhases.map((phase) => (
            <option key={phase} value={phase}>
              {phase}
            </option>
          ))}
        </select>

        <button className="btn btn-primary" onClick={fetchData}>
          Refresh
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div style={{ display: 'flex', flexWrap: 'wrap' }}>
        {STATUS_ORDER.map((status) => (
          <div key={status} className="kanban-column" style={{ flex: '1', minWidth: '200px' }}>
            <div className={`kanban-header status-${status}`}>
              {STATUS_LABELS[status]} ({getTasksByStatus(status).length})
            </div>
            {getTasksByStatus(status).map((task) => (
              <div
                key={task.task_id}
                className={`task-card status-${task.status}`}
                onClick={() => handleTaskClick(task)}
              >
                <div style={{ fontWeight: 'bold' }}>{task.task_id}</div>
                <div style={{ fontSize: '0.9em', color: '#666' }}>
                  {task.payload?.title || 'No title'}
                </div>
                <div style={{ fontSize: '0.8em', marginTop: '4px' }}>
                  <span>Owner: {task.owner_role}</span>
                  {task.phase_id && <span> | Phase: {task.phase_id}</span>}
                </div>
                {task.blocker && (
                  <div style={{ fontSize: '0.8em', color: '#f44336', marginTop: '4px' }}>
                    Blocked: {task.blocker.substring(0, 50)}...
                  </div>
                )}
              </div>
            ))}
          </div>
        ))}
      </div>

      {selectedTask && (
        <TaskDetailModal
          task={selectedTask}
          onClose={() => setSelectedTask(null)}
          onUpdate={handleTaskUpdate}
        />
      )}
    </div>
  );
};

export default KanbanBoard;
