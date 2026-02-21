import React, { useEffect, useState, useCallback, useContext } from 'react';
import { useNavigate } from 'react-router-dom';
import { leaveAPI } from '../api/api';
import { AuthContext } from '../context/AuthContext';
import AdminActionModal from '../components/AdminActionModal';
import StudentList from '../components/StudentList';
import AdminAnalytics from '../components/AdminAnalytics';
import CreateStudentModal from '../components/CreateStudentModal';
import '../styles/AdminDashboard.css';

const AdminDashboard = () => {
  const navigate = useNavigate();
  const { user, logout } = useContext(AuthContext);
  const [activeTab, setActiveTab] = useState('dashboard'); // 'dashboard' or 'students'
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);

  const [stats, setStats] = useState({
    total_requests: 0,
    pending_requests: 0,
    approved_requests: 0,
    rejected_requests: 0,
    total_students: 0 // Assumes backend provides this or we fetch it separately
  });

  const [leaves, setLeaves] = useState([]);
  const [filteredLeaves, setFilteredLeaves] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Modal State
  const [modalOpen, setModalOpen] = useState(false);
  const [selectedLeave, setSelectedLeave] = useState(null);
  const [actionType, setActionType] = useState(''); // 'approve' or 'reject'

  // ================= FETCH DATA =================
  const fetchDashboardData = useCallback(async () => {
    try {
      const [statsRes, leavesRes] = await Promise.all([
        leaveAPI.getAdminStats(),
        leaveAPI.getAdminLeaves(),
      ]);

      const normalizedLeaves = (leavesRes.data || []).map((l) => ({
        ...l,
        status: l.status || l.admin_status || 'pending',
      }));

      // Sort by newest first
      const sortedLeaves = normalizedLeaves.sort((a, b) => b.id - a.id);

      setStats(statsRes.data || {});
      setLeaves(sortedLeaves);
      setFilteredLeaves(sortedLeaves);
      setError('');
    } catch (err) {
      console.error('Failed to load admin data:', err);
      // Handle 401 implicitly via interceptor, but don't redirect here manually to avoid loops
      setError('Failed to load dashboard data. Please try refreshing.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  // ================= ACTIONS =================
  const openActionModal = (leave, type) => {
    setSelectedLeave(leave);
    setActionType(type);
    setModalOpen(true);
  };

  const handleConfirmAction = async (id, remarks) => {
    try {
      let response;
      if (actionType === 'approve') {
        response = await leaveAPI.approveLeave(id, remarks);
      } else {
        response = await leaveAPI.rejectLeave(id, remarks);
      }

      const { email_sent } = response.data;
      const actionText = actionType === 'approve' ? 'Approved' : 'Rejected';
      const emailText = email_sent ? 'Parent has been notified via email.' : 'However, parent notification email failed to send.';

      alert(`Leave ${actionText} successfully! ${emailText}`);

      // Refresh data after successful action
      await fetchDashboardData();
    } catch (err) {
      console.error('Action failed:', err);
      alert(`Failed to ${actionType} leave. Please try again.`);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  // ================= FILTER =================
  const filterByStatus = (status) => {
    if (status === 'all') {
      setFilteredLeaves(leaves);
    } else {
      setFilteredLeaves(leaves.filter((l) => l.status === status));
    }
  };

  if (loading) return <div className="loading-container"><div className="spinner"></div><p>Loading Dashboard...</p></div>;

  return (
    <div className="admin-dashboard-container">
      {/* ===== SIDEBAR ===== */}
      <aside className="admin-sidebar">
        <div className="sidebar-header">
          <h2>LeaveLink Admin</h2>
        </div>

        <nav className="sidebar-nav">
          <button
            className={`nav-item ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <span className="nav-icon">📊</span>
            Leave Requests
          </button>

          <button
            className={`nav-item ${activeTab === 'students' ? 'active' : ''}`}
            onClick={() => setActiveTab('students')}
          >
            <span className="nav-icon">👥</span>
            Manage Students
          </button>
        </nav>

        <div className="sidebar-footer">
          <div className="admin-user-info">
            <span>{user?.name || user?.first_name || 'Admin'}</span>
          </div>
          <button onClick={handleLogout} className="logout-btn-sidebar">
            Logout
          </button>
        </div>
      </aside>

      {/* ===== MAIN CONTENT ===== */}
      <main className="admin-main">
        {activeTab === 'dashboard' ? (
          <>
            <div className="content-header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h1 style={{ color: 'white' }}>Dashboard Overview</h1>
              <button
                className="btn-primary"
                onClick={() => setIsCreateModalOpen(true)}
                style={{ padding: '10px 20px', backgroundColor: '#2ecc71', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
              >
                + Create Student
              </button>
            </div>

            {error && <div className="error-banner">{error}</div>}

            {/* Analytics Section */}
            <AdminAnalytics />

            {/* ===== TABLE ===== */}
            <div className="table-section">
              <h2>Student Leave Requests</h2>
              <div className="table-wrapper">
                <table>
                  <thead>
                    <tr>
                      <th>Date Applied</th>
                      <th>Student Info</th>
                      <th>Leave Details</th>
                      <th>Dates</th>
                      <th>Duration</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredLeaves.length === 0 ? (
                      <tr>
                        <td colSpan="7" className="no-data">No leave requests found</td>
                      </tr>
                    ) : (
                      filteredLeaves.map((leave) => {
                        const studentName = leave.student_detail?.user?.first_name
                          ? `${leave.student_detail.user.first_name} ${leave.student_detail.user.last_name}`
                          : 'Unknown Student';
                        const regNo = leave.student_detail?.registration_number || 'N/A';
                        const dept = leave.student_detail?.department || 'N/A';
                        const semester = leave.student_detail?.semester || 'N/A';

                        return (
                          <tr key={leave.id} className={`row-${leave.status}`}>
                            <td>{new Date(leave.created_at || Date.now()).toLocaleDateString()}</td>
                            <td>
                              <div className="student-info">
                                <strong>{studentName}</strong>
                                <span>{regNo} | {dept} - Sem {semester}</span>
                              </div>
                            </td>
                            <td>
                              <div className="leave-reason">
                                <span className="leave-type badge">{leave.leave_type || 'General'}</span>
                                <p title={leave.reason}>{leave.reason}</p>
                                {leave.document && (
                                  <a
                                    href={leave.document}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="doc-link"
                                    title="View Supporting Document"
                                    style={{ fontSize: '0.8rem', color: '#818cf8', display: 'block', marginTop: '5px' }}
                                  >
                                    📄 Supporting Doc
                                  </a>
                                )}
                              </div>
                            </td>
                            <td>
                              <div className="date-range">
                                <span>From: {leave.from_date}</span>
                                <span>To: {leave.to_date}</span>
                              </div>
                            </td>
                            <td>{leave.number_of_days} Days</td>
                            <td>
                              <span className={`status-badge ${leave.status}`}>
                                {leave.status.toUpperCase()}
                              </span>
                            </td>
                            <td>
                              {leave.status === 'pending' ? (
                                <div className="action-buttons">
                                  <button
                                    className="btn-icon approve"
                                    onClick={() => openActionModal(leave, 'approve')}
                                    title="Approve"
                                  >
                                    ✓
                                  </button>
                                  <button
                                    className="btn-icon reject"
                                    onClick={() => openActionModal(leave, 'reject')}
                                    title="Reject"
                                  >
                                    ✕
                                  </button>
                                </div>
                              ) : (
                                <span className="action-done">—</span>
                              )}
                            </td>
                          </tr>
                        );
                      })
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        ) : (
          <div className="students-view">
            <div className="content-header">
              <h1>Manage Key Student Data</h1>
            </div>
            <StudentList />
          </div>
        )}
      </main>

      {selectedLeave && (
        <AdminActionModal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          onConfirm={handleConfirmAction}
          actionType={actionType}
          leaveData={selectedLeave}
        />
      )}

      <CreateStudentModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onSuccess={fetchDashboardData}
      />
    </div>
  );
};

export default AdminDashboard;
