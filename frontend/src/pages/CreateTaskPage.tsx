import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../api';
import './CreateTaskPage.css';

export default function CreateTaskPage() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    task_id: '',
    owner_role: 'full-stack-developer',
    phase: '',
    title: '',
    description: '',
    priority: 'medium',
    tags: '',
    by: 'full-stack-developer',
    force: false
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccess(null);

    try {
      const payload = {
        title: formData.title,
        description: formData.description,
        priority: formData.priority,
        tags: formData.tags.split(',').map(t => t.trim()).filter(Boolean)
      };

      await api.createTask({
        task_id: formData.task_id,
        owner_role: formData.owner_role,
        phase: formData.phase || undefined,
        payload,
        force: formData.force
      }, formData.by);

      setSuccess(`Task ${formData.task_id} created successfully!`);
      setTimeout(() => {
        navigate(`/task/${formData.task_id}`);
      }, 1500);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create task');
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    const { name, value, type } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? (e.target as HTMLInputElement).checked : value
    }));
  };

  return (
    <div className="create-task-page">
      <h1>Create New Task</h1>

      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      <form onSubmit={handleSubmit} className="create-task-form card">
        <div className="form-section">
          <h3>Basic Information</h3>
          
          <div className="form-group">
            <label htmlFor="task_id">Task ID *</label>
            <input
              type="text"
              id="task_id"
              name="task_id"
              value={formData.task_id}
              onChange={handleChange}
              required
              placeholder="e.g., task-001"
            />
          </div>

          <div className="form-group">
            <label htmlFor="owner_role">Owner Role *</label>
            <input
              type="text"
              id="owner_role"
              name="owner_role"
              value={formData.owner_role}
              onChange={handleChange}
              required
              placeholder="e.g., full-stack-developer"
            />
          </div>

          <div className="form-group">
            <label htmlFor="phase">Phase</label>
            <input
              type="text"
              id="phase"
              name="phase"
              value={formData.phase}
              onChange={handleChange}
              placeholder="e.g., sprint-1"
            />
          </div>
        </div>

        <div className="form-section">
          <h3>Task Content</h3>
          
          <div className="form-group">
            <label htmlFor="title">Title *</label>
            <input
              type="text"
              id="title"
              name="title"
              value={formData.title}
              onChange={handleChange}
              required
              placeholder="Task title"
            />
          </div>

          <div className="form-group">
            <label htmlFor="description">Description</label>
            <textarea
              id="description"
              name="description"
              value={formData.description}
              onChange={handleChange}
              rows={5}
              placeholder="Task description"
            />
          </div>

          <div className="form-group">
            <label htmlFor="priority">Priority</label>
            <select
              id="priority"
              name="priority"
              value={formData.priority}
              onChange={handleChange}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="tags">Tags (comma-separated)</label>
            <input
              type="text"
              id="tags"
              name="tags"
              value={formData.tags}
              onChange={handleChange}
              placeholder="e.g., frontend, bug, urgent"
            />
          </div>
        </div>

        <div className="form-section">
          <h3>Creation Options</h3>
          
          <div className="form-group">
            <label htmlFor="by">Created By *</label>
            <input
              type="text"
              id="by"
              name="by"
              value={formData.by}
              onChange={handleChange}
              required
              placeholder="Your role/identifier"
            />
          </div>

          <div className="form-group checkbox">
            <label>
              <input
                type="checkbox"
                name="force"
                checked={formData.force}
                onChange={handleChange}
              />
              Force overwrite if task exists
            </label>
          </div>
        </div>

        <div className="form-actions">
          <button type="submit" disabled={loading}>
            {loading ? 'Creating...' : 'Create Task'}
          </button>
          <button type="button" className="secondary" onClick={() => navigate('/')}>
            Cancel
          </button>
        </div>
      </form>
    </div>
  );
}
