import React, { useState, useEffect, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { leaveAPI, studentAPI } from '../api/api';
import { triggerDownload } from '../services/downloadService';
import '../styles/Dashboard.css';

import StudentProfileModal from '../components/StudentProfileModal';
import AttendancePieChart from '../components/AttendancePieChart';
import LeaveCalendar from '../components/LeaveCalendar';

const StudentDashboard = () => {
  const { user, student, logout, loading: authLoading } = useContext(AuthContext);
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [leaves, setLeaves] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [isProfileModalOpen, setIsProfileModalOpen] = useState(false);
  const [activeTab, setActiveTab] = useState('overview'); // tabs: 'overview', 'history', 'calendar'
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    // Get token from localStorage first (most reliable)
    const token = localStorage.getItem('authToken');

    console.log('StudentDashboard mount check:', {
      hasToken: !!token,
      authLoading,
      user: user?.email
    });

    // If we're still in loading state, wait
    if (authLoading) {
      return;
    }

    // If we have a token, we're logged in - proceed
    if (token) {
      console.log('Token found, user is authenticated');
      fetchData();
      return;
    }

    // No token found - redirect to login
    console.log('No token found, redirecting to login');
    navigate('/login');
  }, [authLoading, navigate]);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError('');

      // Try to fetch data from API
      try {
        const [summaryRes, leavesRes] = await Promise.all([
          leaveAPI.getSummary(),
          leaveAPI.getMyLeaves(),
        ]);
        setSummary(summaryRes.data);
        setLeaves(leavesRes.data);
      } catch (apiErr) {
        // If API fails, show demo data
        const errorDetail = apiErr.response?.data?.error || apiErr.response?.data?.detail || apiErr.message;
        console.error('API Error Details:', errorDetail);

        // Demo data for testing
        setSummary({
          total_leaves_applied: 0,
          approved_leaves: 0,
          rejected_leaves: 0,
          pending_leaves: 0,
        });
        setLeaves([]);

        // Show helpful error message
        if (apiErr.response?.status === 404) {
          setError('Student profile not found. Please contact admin.');
        } else if (apiErr.response?.status === 401) {
          setError('Session expired. Please login again.');
        } else {
          setError(`Unable to load leave data. ${errorDetail ? 'Error: ' + errorDetail : 'Please try again.'}`);
        }
      }
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const handleDownloadPDF = async () => {
    try {
      setDownloading(true);
      const response = await studentAPI.downloadAttendancePDF();
      triggerDownload(response.data, `attendance_report_${student?.register_number || 'student'}.pdf`);
    } catch (err) {
      console.error('Download error:', err);
      alert('Failed to download PDF. Please try again.');
    } finally {
      setDownloading(false);
    }
  };

  const getStatusColor = (status) => {
    const colors = {
      'pending': '#f1c40f', // Yellow/Orange
      'approved': '#2ecc71', // Green
      'rejected': '#e74c3c', // Red
    };
    return colors[status] || '#95a5a6'; // Gray default
  };

  if (loading) return <div className="loading">Loading...</div>;

  return (
    <div className="dashboard">
      {authLoading ? (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
          <p>Loading dashboard...</p>
        </div>
      ) : (
        <>
          <nav className="navbar">
            <div className="nav-left">
              <h1>LeaveLink</h1>
            </div>
            <div className="nav-right">
              <span className="user-info">Welcome, {user?.first_name}</span>
              <button onClick={handleLogout} className="btn-logout">
                Logout
              </button>
            </div>
          </nav>

          <div className="dashboard-container">
            {error && <div className="error-message">{error}</div>}

            <div className="main-content">
              {/* Left Sidebar - Student Info */}
              <aside className="sidebar">
                <section className="student-info">
                  <div style={{ marginBottom: '15px' }}>
                    <h2 style={{ margin: 0, borderBottom: '1px solid rgba(255,255,255,0.3)', paddingBottom: '10px' }}>Your Information</h2>
                  </div>

                  <div className="info-grid">
                    <div className="info-item">
                      <label>Name:</label>
                      <span>{user?.first_name} {user?.last_name}</span>
                    </div>
                    <div className="info-item">
                      <label>Email:</label>
                      <span>{user?.email}</span>
                    </div>
                    {student && (
                      <>
                        <div className="info-item">
                          <label>Register Number:</label>
                          <span>{student.register_number}</span>
                        </div>
                        <div className="info-item">
                          <label>Department:</label>
                          <span>{student.department}</span>
                        </div>
                        <div className="info-item">
                          <label>Semester:</label>
                          <span>{student.semester}</span>
                        </div>
                        <div className="info-item">
                          <label>Phone:</label>
                          <span>{student.phone_number}</span>
                        </div>
                      </>
                    )}
                  </div>

                  <button
                    onClick={() => setIsProfileModalOpen(true)}
                    className="btn-edit-profile"
                  >
                    Edit Profile
                  </button>
                </section>
              </aside>

              {/* Center & Right - Leave Summary and Requests */}
              <div className="content-main">
                {/* Tabs */}
                <div className="dashboard-tabs">
                  <button
                    className={`tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
                    onClick={() => setActiveTab('overview')}
                  >
                    Overview
                  </button>
                  <button
                    className={`tab-btn ${activeTab === 'history' ? 'active' : ''}`}
                    onClick={() => setActiveTab('history')}
                  >
                    Leave History
                  </button>
                  <button
                    className={`tab-btn ${activeTab === 'calendar' ? 'active' : ''}`}
                    onClick={() => setActiveTab('calendar')}
                  >
                    📆 Calendar View
                  </button>
                </div>

                {/* Overvew Tab */}
                {activeTab === 'overview' && (
                  <>
                    {summary && (
                      <section className="leave-summary">
                        <h2>Leave Summary</h2>
                        <div className="summary-grid">
                          <div className="summary-card">
                            <h3>{summary.total_leaves_applied}</h3>
                            <p>Total Applied</p>
                          </div>
                          <div className="summary-card approved">
                            <h3>{summary.approved_leaves}</h3>
                            <p>Approved</p>
                          </div>
                          <div className="summary-card rejected">
                            <h3>{summary.rejected_leaves}</h3>
                            <p>Rejected</p>
                          </div>
                          <div className="summary-card pending">
                            <h3>{summary.pending_leaves}</h3>
                            <p>Pending Admin</p>
                          </div>
                        </div>

                        {/* Apply Leave Button */}
                        <div className="actions">
                          <button
                            onClick={() => navigate('/student/apply-leave')}
                            className="btn-primary btn-large"
                          >
                            + Apply for Leave
                          </button>

                          <button
                            onClick={handleDownloadPDF}
                            className="btn-secondary btn-large"
                            disabled={downloading}
                            style={{ marginLeft: '10px', backgroundColor: '#34495e' }}
                          >
                            {downloading ? 'Generating PDF...' : '📄 Download Attendance Report'}
                          </button>
                        </div>
                      </section>
                    )}
                    {/* Attendance Chart */}
                    <AttendancePieChart />
                  </>
                )}

                {/* Leave History Tab */}
                {activeTab === 'history' && (
                  <section className="leaves-table">
                    <h2>Your Leave Requests</h2>
                    {leaves.length === 0 ? (
                      <p className="no-data">No leave requests yet.</p>
                    ) : (
                      <table>
                        <thead>
                          <tr>
                            <th>Leave Type</th>
                            <th>From Date</th>
                            <th>To Date</th>
                            <th>Days</th>
                            <th>Status</th>
                            <th>Created</th>
                          </tr>
                        </thead>
                        <tbody>
                          {leaves.map((leave) => (
                            <tr key={leave.id}>
                              <td>{leave.leave_type}</td>
                              <td>{new Date(leave.from_date).toLocaleDateString()}</td>
                              <td>{new Date(leave.to_date).toLocaleDateString()}</td>
                              <td>{leave.number_of_days}</td>
                              <td>
                                <span
                                  className="status-badge"
                                  style={{
                                    backgroundColor: getStatusColor(leave.status),
                                    color: 'white',
                                    padding: '5px 10px',
                                    borderRadius: '15px',
                                    fontSize: '0.85rem'
                                  }}
                                >
                                  {leave.status ? leave.status.charAt(0).toUpperCase() + leave.status.slice(1) : 'Pending'}
                                </span>
                              </td>
                              <td>{new Date(leave.created_at).toLocaleDateString()}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    )}
                  </section>
                )}

                {/* Calendar View Tab */}
                {activeTab === 'calendar' && (
                  <LeaveCalendar />
                )}
              </div>
            </div>
          </div>

          {student && (
            <StudentProfileModal
              isOpen={isProfileModalOpen}
              onClose={() => setIsProfileModalOpen(false)}
              student={student}
              onUpdateSuccess={() => window.location.reload()} // Simple reload to refresh context/data
            />
          )}
        </>
      )}
    </div>
  );
};

export default StudentDashboard;
