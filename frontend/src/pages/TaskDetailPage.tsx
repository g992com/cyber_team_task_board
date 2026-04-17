import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api';
import type { Task, TaskStatus } from '../types';
import './TaskDetailPage.css';

const VALID_STATUSES: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval'];

export default function TaskDetailPage() {
  const { taskId } = useParams<{ taskId: string }>();
  const navigate = useNavigate();
  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actor, setActor] = useState('full-stack-developer');
  const [updateStatus, setUpdateStatus] = useState<TaskStatus | ''>('');
  const [blocker, setBlocker] = useState('');
  const [resultLink, setResultLink] = useState('');
  const [actionError, setActionError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);

  useEffect(() => {
    if (taskId) {
      loadTask();
    }
  }, [taskId]);

  const loadTask = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getTask(taskId!);
      setTask(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load task');
    } finally {
      setLoading(false);
    }
  };

  const handleClaim = async () => {
    try {
      setActionError(null);
      setActionSuccess(null);
      await api.claimTask(taskId!, actor);
      setActionSuccess('Task claimed successfully!');
      loadTask();
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Failed to claim task');
    }
  };

  const handleUpdate = async () => {
    try {
      setActionError(null);
      setActionSuccess(null);
      
      const updateData: any = { by: actor };
      if (updateStatus) updateData.status = updateStatus;
      if (blocker) updateData.blocker = blocker;
      if (resultLink) updateData.add_result = resultLink;
      
      await api.updateTask(taskId!, updateData);
      setActionSuccess('Task updated successfully!');
      setUpdateStatus('');
      setBlocker('');
      setResultLink('');
      loadTask();
    } catch (err: any) {
      setActionError(err.response?.data?.detail || 'Failed to update task');
    }
  };

  const getStatusBadgeClass = (status: TaskStatus) => {
    return `badge badge-${status}`;
  };

  if (loading) {
    return <div className="loading">Loading task...</div>;
  }

  if (error) {
    return <div className="error">{error}</div>;
  }

  if (!task) {
    return <div className="error">Task not found</div>;
  }

  const canClaim = task.status === 'todo' && !task.is_stale && task.owner_role === actor;
  const canUpdate = task.owner_role === actor;

  return (
    <div className="task-detail-page">
      <div className="task-header-section">
        <h1>{task.payload.title}</h1>
        <span className={getStatusBadgeClass(task.status)}>
          {task.status.replace('_', ' ').toUpperCase()}
        </span>
      </div>

      {task.is_stale && (
        <div className="alert alert-warning">
          This task is stale. The payload has been updated after the last markdown render.
        </div>
      )}

      {actionError && (
        <div className="alert alert-error">{actionError}</div>
      )}

      {actionSuccess && (
        <div className="alert alert-success">{actionSuccess}</div>
      )}

      <div className="task-detail-grid">
        <div className="task-info card">
          <h3>Task Information</h3>
          <div className="info-row">
            <label>Task ID:</label>
            <code>{task.task_id}</code>
          </div>
          <div className="info-row">
            <label>Owner Role:</label>
            <span>{task.owner_role}</span>
          </div>
          <div className="info-row">
            <label>Phase:</label>
            <span>{task.phase_id || 'N/A'}</span>
          </div>
          <div className="info-row">
            <label>Created:</label>
            <span>{new Date(task.created_at).toLocaleString()}</span>
          </div>
          <div className="info-row">
            <label>Updated:</label>
            <span>{new Date(task.updated_at).toLocaleString()}</span>
          </div>
          {task.claimed_by && (
            <>
              <div className="info-row">
                <label>Claimed By:</label>
                <span>{task.claimed_by}</span>
              </div>
              <div className="info-row">
                <label>Claimed At:</label>
                <span>{new Date(task.claimed_at!).toLocaleString()}</span>
              </div>
            </>
          )}
        </div>

        <div className="task-payload card">
          <h3>Payload (Source of Truth)</h3>
          <pre>{JSON.stringify(task.payload, null, 2)}</pre>
        </div>

        {task.blocker && (
          <div className="task-blocker card">
            <h3>Blocker</h3>
            <p>{task.blocker}</p>
          </div>
        )}

        {task.result_links && task.result_links.length > 0 && (
          <div className="task-results card">
            <h3>Result Links</h3>
            <ul>
              {task.result_links.map((link, idx) => (
                <li key={idx}>
                  <a href={link} target="_blank" rel="noopener noreferrer">{link}</a>
                </li>
              ))}
            </ul>
          </div>
        )}

        <div className="task-actions card">
          <h3>Actions</h3>
          
          <div className="form-group">
            <label>Actor (Your Role):</label>
            <input
              type="text"
              value={actor}
              onChange={(e) => setActor(e.target.value)}
              placeholder="Enter your role"
            />
          </div>

          {canClaim && (
            <div className="action-section">
              <h4>Claim Task</h4>
              <button onClick={handleClaim}>Claim Task</button>
            </div>
          )}

          {canUpdate && (
            <div className="action-section">
              <h4>Update Task</h4>
              
              <div className="form-group">
                <label>New Status:</label>
                <select
                  value={updateStatus}
                  onChange={(e) => setUpdateStatus(e.target.value as TaskStatus)}
                >
                  <option value="">Select status...</option>
                  {VALID_STATUSES.map(s => (
                    <option key={s} value={s}>{s.replace('_', ' ')}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Blocker (required if setting to blocked):</label>
                <textarea
                  value={blocker}
                  onChange={(e) => setBlocker(e.target.value)}
                  rows={3}
                  placeholder="Enter blocker reason..."
                />
              </div>

              <div className="form-group">
                <label>Add Result Link:</label>
                <input
                  type="text"
                  value={resultLink}
                  onChange={(e) => setResultLink(e.target.value)}
                  placeholder="https://..."
                />
              </div>

              <button onClick={handleUpdate}>Update Task</button>
            </div>
          )}

          {!canUpdate && (
            <p className="permission-note">
              Only <strong>{task.owner_role}</strong> can update this task.
            </p>
          )}
        </div>
      </div>

      <div className="task-markdown card">
        <h3>Markdown View (Rendered)</h3>
        <div className="markdown-content">
          <pre>{task.markdown}</pre>
        </div>
      </div>
    </div>
  );
}
