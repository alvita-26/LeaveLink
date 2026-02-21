import React, { useState, useEffect } from 'react';
import { studentAPI } from '../api/api';
import { triggerDownload } from '../services/downloadService';
import EditStudentModal from './EditStudentModal';
import ViewStudentModal from './ViewStudentModal';

const StudentList = () => {
    const [students, setStudents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [selectedStudent, setSelectedStudent] = useState(null);
    const [isEditModalOpen, setIsEditModalOpen] = useState(false);
    const [isViewModalOpen, setIsViewModalOpen] = useState(false);

    const fetchStudents = async () => {
        try {
            setLoading(true);
            const response = await studentAPI.getAllStudents();
            if (response.data && response.data.results) {
                setStudents(response.data.results);
            } else if (Array.isArray(response.data)) {
                setStudents(response.data);
            } else {
                setStudents([]);
            }
            setError('');
        } catch (err) {
            console.error('Failed to fetch students:', err);
            setError('Failed to load students.');
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchStudents();
    }, []);

    const handleViewClick = (student) => {
        studentAPI.getStudent(student.id)
            .then(res => {
                setSelectedStudent(res.data);
                setIsViewModalOpen(true);
            })
            .catch(err => {
                console.error("Error fetching full student details:", err);
                alert("Failed to fetch student details.");
            });
    };

    const handleEditClick = (student) => {
        studentAPI.getStudent(student.id)
            .then(res => {
                setSelectedStudent(res.data);
                setIsEditModalOpen(true);
            })
            .catch(err => {
                console.error("Error fetching full student details:", err);
                alert("Failed to fetch student details.");
            });
    };

    const handleDeleteClick = async (student) => {
        if (window.confirm(`Are you sure you want to delete student ${student.user.first_name} ${student.user.last_name}?`)) {
            try {
                await studentAPI.deleteStudent(student.id);
                alert("Student deleted successfully.");
                fetchStudents();
            } catch (err) {
                console.error("Failed to delete student:", err);
                alert("Failed to delete student.");
            }
        }
    };

    const handleResetPassword = async (student) => {
        const newPassword = window.prompt(`Enter temporary password for ${student.user.first_name}:`);
        if (newPassword && newPassword.length >= 6) {
            try {
                await studentAPI.adminResetPassword(student.id, newPassword);
                alert("Password reset successfully.");
            } catch (err) {
                console.error("Failed to reset password:", err);
                alert("Failed to reset password.");
            }
        }
    };

    const handleDownloadPDF = async (studentToDownload) => {
        try {
            const response = await studentAPI.adminDownloadAttendancePDF(studentToDownload.id);
            triggerDownload(response.data, `attendance_report_${studentToDownload.register_number}.pdf`);
        } catch (err) {
            console.error('Download error:', err);
            alert('Failed to download PDF.');
        }
    };

    const handleModalClose = () => {
        setIsEditModalOpen(false);
        setIsViewModalOpen(false);
        setSelectedStudent(null);
    };

    const handleUpdateSuccess = () => {
        fetchStudents();
        handleModalClose();
    };

    if (loading) return <div className="loading-container"><div className="spinner"></div><p>Loading Students...</p></div>;
    if (error) return <div className="error-banner">{error}</div>;

    return (
        <div className="table-section">
            <div style={{ marginBottom: '20px' }}>
                <h2>Manage Students</h2>
            </div>
            <div className="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Name</th>
                            <th>Email</th>
                            <th>Reg No</th>
                            <th>Dept</th>
                            <th>Sem</th>
                            <th>Parent Info</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        {students.length === 0 ? (
                            <tr><td colSpan="8" className="no-data">No students registered.</td></tr>
                        ) : (
                            students.map(student => (
                                <tr key={student.id}>
                                    <td>{student.id}</td>
                                    <td>{student.user?.first_name} {student.user?.last_name}</td>
                                    <td>{student.user?.email}</td>
                                    <td>{student.register_number}</td>
                                    <td>{student.department?.replace('_', ' ').toUpperCase()}</td>
                                    <td>{student.semester}</td>
                                    <td>
                                        <div style={{ fontSize: '0.85em' }}>
                                            <strong>{student.parent_name}</strong><br />
                                            {student.parent_email}
                                        </div>
                                    </td>
                                    <td>
                                        <div className="action-buttons" style={{ gap: '5px', display: 'flex', flexWrap: 'wrap' }}>
                                            <button
                                                className="btn-view"
                                                onClick={() => handleViewClick(student)}
                                                style={{ backgroundColor: '#2ecc71', color: 'white', padding: '5px 8px', fontSize: '0.75em', border: 'none', borderRadius: '4px' }}
                                                title="View"
                                            >
                                                👁️ View
                                            </button>
                                            <button
                                                className="btn-pdf"
                                                onClick={() => handleDownloadPDF(student)}
                                                style={{ backgroundColor: '#2980b9', color: 'white', padding: '5px 8px', fontSize: '0.75em', border: 'none', borderRadius: '4px' }}
                                                title="Download PDF"
                                            >
                                                📄 PDF
                                            </button>
                                            <button
                                                className="btn-edit"
                                                onClick={() => handleEditClick(student)}
                                                style={{ backgroundColor: '#4a90e2', color: 'white', padding: '5px 8px', fontSize: '0.75em', border: 'none', borderRadius: '4px' }}
                                                title="Edit"
                                            >
                                                ✏️ Edit
                                            </button>
                                            <button
                                                className="btn-reset"
                                                onClick={() => handleResetPassword(student)}
                                                style={{ backgroundColor: '#f39c12', color: 'white', padding: '5px 8px', fontSize: '0.75em', border: 'none', borderRadius: '4px' }}
                                                title="Reset Password"
                                            >
                                                🔑 Reset
                                            </button>
                                            <button
                                                className="btn-delete"
                                                onClick={() => handleDeleteClick(student)}
                                                style={{ backgroundColor: '#e74c3c', color: 'white', padding: '5px 8px', fontSize: '0.75em', border: 'none', borderRadius: '4px' }}
                                                title="Delete"
                                            >
                                                🗑️ Del
                                            </button>
                                        </div>
                                    </td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

            {selectedStudent && (
                <>
                    <EditStudentModal
                        isOpen={isEditModalOpen}
                        onClose={handleModalClose}
                        student={selectedStudent}
                        onSuccess={handleUpdateSuccess}
                    />
                    <ViewStudentModal
                        isOpen={isViewModalOpen}
                        onClose={handleModalClose}
                        student={selectedStudent}
                    />
                </>
            )}
        </div>
    );
};

export default StudentList;
