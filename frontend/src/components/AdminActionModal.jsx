import React, { useState } from 'react';
import '../styles/AdminDashboard.css'; // Reusing dashboard styles for consistency

const AdminActionModal = ({ isOpen, onClose, onConfirm, actionType, leaveData }) => {
  const [remarks, setRemarks] = useState('');
  const [loading, setLoading] = useState(false);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!remarks.trim()) {
      alert('Please enter remarks');
      return;
    }

    setLoading(true);
    await onConfirm(leaveData.id, remarks);
    setLoading(false);
    setRemarks('');
    onClose();
  };

  const isApprove = actionType === 'approve';

  return (
    <div className="modal-overlay">
      <div className="modal-content">
        <h2>{isApprove ? 'Approve Leave' : 'Reject Leave'}</h2>

        <div className="modal-details">
          <p><strong>Student:</strong> {leaveData?.student_detail?.user?.first_name} {leaveData?.student_detail?.user?.last_name}</p>
          <p><strong>Reason:</strong> {leaveData?.reason}</p>
          <p><strong>Days:</strong> {leaveData?.number_of_days}</p>
          {leaveData?.document && (
            <p>
              <strong>Supporting Document:</strong>{' '}
              <a
                href={leaveData.document}
                target="_blank"
                rel="noopener noreferrer"
                style={{ color: '#6366f1', textDecoration: 'underline' }}
              >
                View Document
              </a>
            </p>
          )}
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Remarks *</label>
            <textarea
              value={remarks}
              onChange={(e) => setRemarks(e.target.value)}
              placeholder={`Enter reason for ${isApprove ? 'approval' : 'rejection'}...`}
              rows="3"
            />
          </div>

          <div className="modal-actions">
            <button type="button" className="btn-secondary" onClick={onClose} disabled={loading}>
              Cancel
            </button>
            <button
              type="submit"
              className={`btn-${isApprove ? 'approve' : 'reject'}`}
              disabled={loading}
            >
              {loading ? 'Processing...' : (isApprove ? 'Confirm Approve' : 'Confirm Reject')}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AdminActionModal;
