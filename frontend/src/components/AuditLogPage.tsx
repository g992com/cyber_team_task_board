import React, { useState, useEffect } from 'react';
import { auditApi } from '../api';
import { AuditLog } from '../types';

const AuditLogPage: React.FC = () => {
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [targetFilter, setTargetFilter] = useState('');

  const fetchLogs = async () => {
    try {
      setLoading(true);
      const data = await auditApi.list({
        target: targetFilter || undefined,
        limit: 200,
      });
      setLogs(data);
      setError(null);
    } catch (err: any) {
      setError(err.message || 'Failed to load audit logs');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLogs();
  }, [targetFilter]);

  return (
    <div>
      <h1>Audit Logs</h1>

      <div className="filter-bar">
        <input
          type="text"
          placeholder="Filter by task ID..."
          value={targetFilter}
          onChange={(e) => setTargetFilter(e.target.value)}
        />
        <button className="btn btn-primary" onClick={fetchLogs}>
          Refresh
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div className="loading">Loading...</div>
      ) : (
        <div style={{ background: 'white', borderRadius: '8px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          {logs.length === 0 ? (
            <div style={{ padding: '20px', textAlign: 'center', color: '#666' }}>
              No audit logs found
            </div>
          ) : (
            logs.map((log) => (
              <div key={log.id} className={`audit-log ${log.result}`}>
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '4px' }}>
                  <strong>{log.action}</strong>
                  <span style={{ fontSize: '0.85em', color: '#666' }}>
                    {new Date(log.created_at).toLocaleString()}
                  </span>
                </div>
                <div>
                  <strong>Who:</strong> {log.who} | <strong>Target:</strong> {log.target}
                </div>
                {log.params_summary && (
                  <div style={{ fontSize: '0.9em', color: '#666' }}>
                    <strong>Params:</strong> {log.params_summary}
                  </div>
                )}
                <div>
                  <strong>Result:</strong>{' '}
                  <span style={{ color: log.result === 'success' ? '#4caf50' : '#f44336' }}>
                    {log.result}
                  </span>
                </div>
                {log.error && (
                  <div className="alert alert-error" style={{ marginTop: '8px', fontSize: '0.9em' }}>
                    {log.error}
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};

export default AuditLogPage;
