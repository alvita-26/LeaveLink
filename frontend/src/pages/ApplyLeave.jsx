import React, { useState, useContext, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { leaveAPI } from '../api/api';
import '../styles/Form.css';

const ApplyLeave = () => {
  const { user } = useContext(AuthContext);
  const navigate = useNavigate();

  const [formData, setFormData] = useState({
    leave_type: 'medical',
    from_date: '',
    to_date: '',
    reason: '',
  });
  const [selectedFile, setSelectedFile] = useState(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  // Check authorization
  useEffect(() => {
    const token = localStorage.getItem('authToken');
    const userStr = localStorage.getItem('user');

    if (!token || !userStr) {
      navigate('/login');
      return;
    }

    const parsedUser = JSON.parse(userStr);
    if (parsedUser.role !== 'student') {
      navigate('/admin/dashboard');
      return;
    }
  }, [navigate]);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      // Basic size validation (5MB)
      if (file.size > 5 * 1024 * 1024) {
        setError('File size must be under 5MB');
        e.target.value = ''; // Reset input
        setSelectedFile(null);
        return;
      }

      // Type validation
      const allowedTypes = ['application/pdf', 'image/jpeg', 'image/jpg', 'image/png'];
      if (!allowedTypes.includes(file.type)) {
        setError('Only PDF, JPG, and PNG files are allowed');
        e.target.value = ''; // Reset input
        setSelectedFile(null);
        return;
      }

      setError('');
      setSelectedFile(file);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    // Validate dates
    if (!formData.from_date || !formData.to_date) {
      setError('Both dates are required');
      return;
    }

    if (new Date(formData.to_date) < new Date(formData.from_date)) {
      setError('End date must be after or equal to start date');
      return;
    }

    if (!formData.reason.trim()) {
      setError('Reason is required');
      return;
    }

    try {
      setLoading(true);
      setError('');

      const submitData = new FormData();
      submitData.append('leave_type', formData.leave_type);
      submitData.append('from_date', formData.from_date);
      submitData.append('to_date', formData.to_date);
      submitData.append('reason', formData.reason);
      if (selectedFile) {
        submitData.append('document', selectedFile);
      }

      console.log('Submitting leave request...');

      const response = await leaveAPI.createLeave(submitData);
      console.log('Leave created successfully:', response.data);

      setSuccess('✓ Leave request submitted successfully! Admin will review and notify you via email.');

      // Reset form
      setFormData({
        leave_type: 'medical',
        from_date: '',
        to_date: '',
        reason: '',
      });
      setSelectedFile(null);

      // Redirect after 2 seconds
      setTimeout(() => {
        navigate('/student/dashboard');
      }, 2000);
    } catch (err) {
      console.error('Leave submission error:', {
        status: err.response?.status,
        data: err.response?.data,
        message: err.message,
      });

      // Handle different error response formats
      const errorData = err.response?.data;
      let errorMessage = 'Failed to apply for leave';

      if (Array.isArray(errorData)) {
        errorMessage = errorData.join(', ');
      } else if (typeof errorData === 'string') {
        errorMessage = errorData;
      } else if (errorData?.error) {
        errorMessage = errorData.error;
      } else if (errorData?.detail) {
        errorMessage = errorData.detail;
      } else if (errorData?.student) {
        errorMessage = Array.isArray(errorData.student)
          ? errorData.student.join(', ')
          : errorData.student;
      } else if (typeof errorData === 'object') {
        // Handle field-specific errors
        const errors = Object.entries(errorData)
          .map(([field, messages]) => {
            const msg = Array.isArray(messages)
              ? messages.join(', ')
              : messages;
            return `${field}: ${msg}`;
          })
          .join('; ');
        if (errors) errorMessage = errors;
      }

      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="apply-leave-container">
      <div className="form-card">
        <h1 style={{ color: 'white' }}>📋 Apply for Leave</h1>

        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="leave_type">Leave Type <span className="required">*</span></label>
            <select
              id="leave_type"
              name="leave_type"
              value={formData.leave_type}
              onChange={handleChange}
              required
            >
              <option value="medical">Medical Leave</option>
              <option value="personal">Personal Leave</option>
              <option value="on_duty">On Duty Leave</option>
              <option value="other">Other</option>
            </select>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="from_date">From Date <span className="required">*</span></label>
              <input
                type="date"
                id="from_date"
                name="from_date"
                value={formData.from_date}
                onChange={handleChange}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="to_date">To Date <span className="required">*</span></label>
              <input
                type="date"
                id="to_date"
                name="to_date"
                value={formData.to_date}
                onChange={handleChange}
                required
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="reason">Reason <span className="required">*</span></label>
            <textarea
              id="reason"
              name="reason"
              value={formData.reason}
              onChange={handleChange}
              placeholder="Enter the reason for leave"
              rows="5"
              required
            />
          </div>

          <div className="form-group">
            <label htmlFor="document">Upload Supporting Document (Optional)</label>
            <input
              type="file"
              id="document"
              name="document"
              onChange={handleFileChange}
              accept=".pdf,.jpg,.jpeg,.png"
              className="file-input"
            />
            <small className="help-text" style={{ color: 'rgba(255,255,255,0.6)', marginTop: '4px', display: 'block' }}>
              Accepted formats: PDF, JPG, PNG. Max size: 5MB.
            </small>
          </div>

          <div className="form-actions">
            <button
              type="submit"
              disabled={loading}
              className="btn-submit"
            >
              {loading ? 'Submitting...' : 'Submit Leave Request'}
            </button>
            <button
              type="button"
              onClick={() => navigate('/student/dashboard')}
              className="btn-cancel"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ApplyLeave;
