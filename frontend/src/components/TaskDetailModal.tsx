import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { Task, TaskStatus } from '../types';
import { taskApi } from '../api';

interface Props {
  task: Task;
  onClose: () => void;
  onUpdate: () => void;
}

const STATUS_OPTIONS: TaskStatus[] = ['todo', 'doing', 'blocked', 'done', 'conditional_approval'];

const TaskDetailModal: React.FC<Props> = ({ task, onClose, onUpdate }) => {
  const [action, setAction] = useState<'view' | 'claim' | 'update'>('view');
  const [by, setBy] = useState('');
  const [newStatus, setNewStatus] = useState<TaskStatus>(task.status);
  const [blocker, setBlocker] = useState('');
  const [addResult, setAddResult] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleClaim = async () => {
    if (!by) {
      setError('Please enter your identity (by)');
      return;
    }
    try {
      setLoading(true);
      setError(null);
      await taskApi.claim(task.task_id, by);
      onUpdate();
    } catch (err: any) {
      setError(err.response?.data?.detail?.message || err.message || 'Failed to claim task');
    } finally {
      setLoading(false);
    }
  };

  const handleUpdate = async () => {
    if (!by) {
      setError('Please enter your identity (by)');
      return;
    }
    try {
      setLoading(true);
      setError(null);
      await taskApi.update(task.task_id, {
        status: newStatus,
        by,
        blocker: blocker || undefined,
        add_result: addResult || undefined,
      });
      onUpdate();
    } catch (err: any) {
      setError(err.response?.data?.detail?.message || err.message || 'Failed to update task');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    try {
      setLoading(true);
      setError(null);
      await taskApi.refresh(task.task_id);
      onUpdate();
    } catch (err: any) {
      setError(err.response?.data?.detail?.message || err.message || 'Failed to refresh task');
    } finally {
      setLoading(false);
    }
  };

  const isStale = task.markdown_updated_at && new Date(task.payload_updated_at) > new Date(task.markdown_updated_at);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{task.task_id}</h2>
          <button className="modal-close" onClick={onClose}>
            &times;
          </button>
        </div>

        {error && <div className="alert alert-error">{error}</div>}
        {isStale && <div className="alert alert-warning">Card is stale! Payload was updated after markdown. Please refresh before claiming.</div>}

        <div style={{ marginBottom: '16px' }}>
          <button
            className={`btn ${action === 'view' ? 'btn-primary' : ''}`}
            onClick={() => setAction('view')}
          >
            View
          </button>
          <button
            className={`btn ${action === 'claim' ? 'btn-primary' : ''}`}
            onClick={() => setAction('claim')}
            style={{ marginLeft: '8px' }}
          >
            Claim
          </button>
          <button
            className={`btn ${action === 'update' ? 'btn-primary' : ''}`}
            onClick={() => setAction('update')}
            style={{ marginLeft: '8px' }}
          >
            Update
          </button>
          <button
            className="btn btn-warning"
            onClick={handleRefresh}
            style={{ marginLeft: '8px' }}
            disabled={loading}
          >
            Refresh Markdown
          </button>
        </div>

        {action === 'view' && (
          <div>
            <div className="form-group">
              <label>Status:</label>
              <span className={`status-${task.status}`} style={{ padding: '4px 8px', borderRadius: '4px' }}>
                {task.status}
              </span>
            </div>

            <div className="form-group">
              <label>Owner Role:</label>
              <span>{task.owner_role}</span>
            </div>

            {task.phase_id && (
              <div className="form-group">
                <label>Phase:</label>
                <span>{task.phase_id}</span>
              </div>
            )}

            <div className="form-group">
              <label>Payload:</label>
              <pre style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px', overflow: 'auto' }}>
                {JSON.stringify(task.payload, null, 2)}
              </pre>
            </div>

            {task.markdown && (
              <div className="form-group">
                <label>Markdown:</label>
                <div className="markdown-content" style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px' }}>
                  <ReactMarkdown>{task.markdown}</ReactMarkdown>
                </div>
              </div>
            )}

            {task.blocker && (
              <div className="form-group">
                <label>Blocker:</label>
                <div className="alert alert-error">{task.blocker}</div>
              </div>
            )}

            {task.result_links && task.result_links.length > 0 && (
              <div className="form-group">
                <label>Result Links:</label>
                <ul>
                  {task.result_links.map((link, i) => (
                    <li key={i}>
                      <a href={link} target="_blank" rel="noopener noreferrer">
                        {link}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="form-group">
              <label>Created By:</label>
              <span>{task.created_by}</span>
            </div>

            <div className="form-group">
              <label>Created At:</label>
              <span>{new Date(task.created_at).toLocaleString()}</span>
            </div>

            <div className="form-group">
              <label>Updated At:</label>
              <span>{new Date(task.updated_at).toLocaleString()}</span>
            </div>

            <div className="form-group">
              <label>Payload Updated At:</label>
              <span>{new Date(task.payload_updated_at).toLocaleString()}</span>
            </div>

            {task.markdown_updated_at && (
              <div className="form-group">
                <label>Markdown Updated At:</label>
                <span>{new Date(task.markdown_updated_at).toLocaleString()}</span>
              </div>
            )}
          </div>
        )}

        {action === 'claim' && (
          <div>
            <div className="form-group">
              <label>Your Identity (by):</label>
              <input
                type="text"
                value={by}
                onChange={(e) => setBy(e.target.value)}
                placeholder="Enter your identity"
              />
            </div>
            <button className="btn btn-success" onClick={handleClaim} disabled={loading}>
              {loading ? 'Claiming...' : 'Claim Task'}
            </button>
          </div>
        )}

        {action === 'update' && (
          <div>
            <div className="form-group">
              <label>Your Identity (by):</label>
              <input
                type="text"
                value={by}
                onChange={(e) => setBy(e.target.value)}
                placeholder="Enter your identity"
              />
            </div>

            <div className="form-group">
              <label>New Status:</label>
              <select
                value={newStatus}
                onChange={(e) => setNewStatus(e.target.value as TaskStatus)}
              >
                {STATUS_OPTIONS.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>

            {newStatus === 'blocked' && (
              <div className="form-group">
                <label>Blocker Reason:</label>
                <textarea
                  value={blocker}
                  onChange={(e) => setBlocker(e.target.value)}
                  placeholder="Why is this task blocked?"
                />
              </div>
            )}

            {newStatus === 'done' && (
              <div className="form-group">
                <label>Add Result Link:</label>
                <input
                  type="text"
                  value={addResult}
                  onChange={(e) => setAddResult(e.target.value)}
                  placeholder="https://..."
                />
              </div>
            )}

            <button className="btn btn-success" onClick={handleUpdate} disabled={loading}>
              {loading ? 'Updating...' : 'Update Task'}
            </button>
          </div>
        )}
      </div>
    </div>
  );
};

export default TaskDetailModal;
