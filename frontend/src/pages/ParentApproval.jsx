import React, { useState, useEffect } from 'react';
import { useParams, useSearchParams } from 'react-router-dom';
import { leaveAPI } from '../api/api';
import '../styles/ParentApproval.css';

const ParentApproval = () => {
  const { token } = useParams();
  const [searchParams] = useSearchParams();
  const action = searchParams.get('action');
  
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    // Validate token
    if (!token) {
      setError('Invalid approval link');
      setLoading(false);
    } else {
      setLoading(false);
    }
  }, [token]);

  const handleApprove = async () => {
    try {
      setLoading(true);
      await leaveAPI.parentApprove(1, token);
      setSuccess('✓ Leave approved successfully! The institution will be notified.');
      setSubmitted(true);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to approve leave');
    } finally {
      setLoading(false);
    }
  };

  const handleReject = async () => {
    try {
      setLoading(true);
      await leaveAPI.parentReject(1, token);
      setSuccess('✓ Leave rejected successfully! The institution will be notified.');
      setSubmitted(true);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to reject leave');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="parent-approval-page">
      <div className="approval-container">
        <div className="approval-card">
          <div className="card-header">
            <h1>Leave Request Approval</h1>
            <p className="subtitle">No login required - secure approval link</p>
          </div>

          {error && (
            <div className="error-alert">
              <span className="alert-icon">⚠️</span>
              <p>{error}</p>
            </div>
          )}

          {success && (
            <div className="success-alert">
              <span className="alert-icon">✓</span>
              <p>{success}</p>
              <p className="secondary">You can close this window now.</p>
            </div>
          )}

          {!submitted && !error && (
            <div className="approval-content">
              <div className="message">
                <p>
                  Your ward has requested leave from their educational institution. 
                  Please review the details and take action using the buttons below.
                </p>
              </div>

              <div className="action-buttons">
                <button 
                  onClick={handleApprove}
                  disabled={loading}
                  className="btn-approve-large"
                >
                  {loading ? 'Processing...' : '✓ Approve Leave'}
                </button>
                <button 
                  onClick={handleReject}
                  disabled={loading}
                  className="btn-reject-large"
                >
                  {loading ? 'Processing...' : '✕ Reject Leave'}
                </button>
              </div>

              <div className="info-box">
                <p>
                  <strong>Note:</strong> This link is secure and unique to this leave request. 
                  Your response will be recorded immediately.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ParentApproval;
