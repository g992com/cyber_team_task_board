import React, { useState } from 'react';
import { taskApi } from '../api';

const CreateTaskForm: React.FC = () => {
  const [formData, setFormData] = useState({
    task_id: '',
    owner_role: '',
    by: '',
    phase_id: '',
    payload: '{\n  "title": "",\n  "description": ""\n}',
    force: false,
  });
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (!formData.task_id || !formData.owner_role || !formData.by) {
      setError('Task ID, Owner Role, and Your Identity are required');
      return;
    }

    let payloadObj;
    try {
      payloadObj = JSON.parse(formData.payload);
    } catch {
      setError('Invalid JSON in payload');
      return;
    }

    if (!payloadObj.title || !payloadObj.description) {
      setError('Payload must include title and description');
      return;
    }

    try {
      setLoading(true);
      await taskApi.create({
        task_id: formData.task_id,
        owner_role: formData.owner_role,
        by: formData.by,
        phase_id: formData.phase_id || undefined,
        payload: payloadObj,
        force: formData.force,
      });
      setSuccess(`Task ${formData.task_id} created successfully!`);
      setFormData({
        task_id: '',
        owner_role: '',
        by: '',
        phase_id: '',
        payload: '{\n  "title": "",\n  "description": ""\n}',
        force: false,
      });
    } catch (err: any) {
      setError(err.response?.data?.detail?.message || err.message || 'Failed to create task');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Create Task</h1>

      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Task ID *</label>
          <input
            type="text"
            value={formData.task_id}
            onChange={(e) => setFormData({ ...formData, task_id: e.target.value })}
            placeholder="e.g., TASK-001"
          />
        </div>

        <div className="form-group">
          <label>Owner Role *</label>
          <input
            type="text"
            value={formData.owner_role}
            onChange={(e) => setFormData({ ...formData, owner_role: e.target.value })}
            placeholder="e.g., full-stack-developer"
          />
        </div>

        <div className="form-group">
          <label>Your Identity (by) *</label>
          <input
            type="text"
            value={formData.by}
            onChange={(e) => setFormData({ ...formData, by: e.target.value })}
            placeholder="Who is creating this task?"
          />
        </div>

        <div className="form-group">
          <label>Phase ID (optional)</label>
          <input
            type="text"
            value={formData.phase_id}
            onChange={(e) => setFormData({ ...formData, phase_id: e.target.value })}
            placeholder="e.g., phase-1"
          />
        </div>

        <div className="form-group">
          <label>Payload (JSON) *</label>
          <textarea
            value={formData.payload}
            onChange={(e) => setFormData({ ...formData, payload: e.target.value })}
            rows={10}
            style={{ fontFamily: 'monospace' }}
          />
        </div>

        <div className="form-group">
          <label>
            <input
              type="checkbox"
              checked={formData.force}
              onChange={(e) => setFormData({ ...formData, force: e.target.checked })}
            />
            Force overwrite if task exists
          </label>
        </div>

        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? 'Creating...' : 'Create Task'}
        </button>
      </form>
    </div>
  );
};

export default CreateTaskForm;
