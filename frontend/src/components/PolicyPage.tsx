import React, { useState, useEffect } from 'react';
import { policyApi, boardApi } from '../api';
import { Policy, BoardSummary } from '../types';

const PolicyPage: React.FC = () => {
  const [policy, setPolicy] = useState<Policy | null>(null);
  const [summary, setSummary] = useState<BoardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const [policyData, summaryData] = await Promise.all([
          policyApi.get(),
          boardApi.summary(),
        ]);
        setPolicy(policyData);
        setSummary(summaryData);
        setError(null);
      } catch (err: any) {
        setError(err.message || 'Failed to load policy');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  if (error) {
    return <div className="alert alert-error">{error}</div>;
  }

  return (
    <div>
      <h1>Policy & Summary</h1>

      {summary && (
        <div style={{ marginBottom: '24px' }}>
          <h2>Board Summary</h2>
          <div style={{ display: 'flex', flexWrap: 'wrap' }}>
            <div className="summary-card" style={{ minWidth: '200px' }}>
              <h3>Total Tasks</h3>
              <div style={{ fontSize: '2em', fontWeight: 'bold' }}>{summary.total_tasks}</div>
            </div>

            <div className="summary-card" style={{ minWidth: '200px' }}>
              <h3>By Status</h3>
              {Object.entries(summary.by_status).map(([status, count]) => (
                <div key={status} className="summary-stat">
                  <span>{status}</span>
                  <span>{count}</span>
                </div>
              ))}
            </div>

            <div className="summary-card" style={{ minWidth: '200px' }}>
              <h3>By Role</h3>
              {Object.entries(summary.by_role).map(([role, count]) => (
                <div key={role} className="summary-stat">
                  <span>{role}</span>
                  <span>{count}</span>
                </div>
              ))}
            </div>

            <div className="summary-card" style={{ minWidth: '200px' }}>
              <h3>Doing Count by Role</h3>
              {Object.entries(summary.doing_count_by_role).map(([role, count]) => (
                <div key={role} className="summary-stat">
                  <span>{role}</span>
                  <span>{count}</span>
                </div>
              ))}
            </div>
          </div>

          {(summary.stale_cards.length > 0 || summary.missing_rereview.length > 0 || summary.multiple_doing_warnings.length > 0) && (
            <div className="summary-card">
              <h3>Warnings</h3>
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
        </div>
      )}

      {policy && (
        <div>
          <h2>Policy (Version {policy.version})</h2>

          <div className="summary-card">
            <h3>Valid Statuses</h3>
            <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
              {policy.valid_statuses.map((status) => (
                <span key={status} className={`status-${status}`} style={{ padding: '4px 12px', borderRadius: '4px' }}>
                  {status}
                </span>
              ))}
            </div>
          </div>

          <div className="summary-card">
            <h3>Claim Rules</h3>
            <pre style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px' }}>
              {JSON.stringify(policy.claim_rules, null, 2)}
            </pre>
          </div>

          <div className="summary-card">
            <h3>Permission Rules</h3>
            <pre style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px' }}>
              {JSON.stringify(policy.permission_rules, null, 2)}
            </pre>
          </div>

          <div className="summary-card">
            <h3>State Transitions</h3>
            <pre style={{ background: '#f5f5f5', padding: '12px', borderRadius: '4px' }}>
              {JSON.stringify(policy.state_transitions, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
};

export default PolicyPage;
