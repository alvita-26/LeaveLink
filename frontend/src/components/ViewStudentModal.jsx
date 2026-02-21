import React from 'react';
import '../styles/Modal.css';

const ViewStudentModal = ({ isOpen, onClose, student }) => {
    if (!isOpen || !student) return null;

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '600px' }}>
                <div className="modal-header">
                    <h3>Student Profile</h3>
                    <button className="close-btn" onClick={onClose}>&times;</button>
                </div>

                <div className="modal-body read-only-view">
                    <div className="form-section">
                        <h4>Personal Details</h4>
                        <div className="details-grid">
                            <div className="detail-item">
                                <label>Name:</label>
                                <span>{student.user?.first_name} {student.user?.last_name}</span>
                            </div>
                            <div className="detail-item">
                                <label>Email:</label>
                                <span>{student.user?.email}</span>
                            </div>
                            <div className="detail-item">
                                <label>Phone:</label>
                                <span>{student.phone_number}</span>
                            </div>
                        </div>
                    </div>

                    <div className="form-section">
                        <h4>Academic Details</h4>
                        <div className="details-grid">
                            <div className="detail-item">
                                <label>Register Number:</label>
                                <span>{student.register_number}</span>
                            </div>
                            <div className="detail-item">
                                <label>Department:</label>
                                <span>{student.department}</span>
                            </div>
                            <div className="detail-item">
                                <label>Semester:</label>
                                <span>{student.semester}</span>
                            </div>
                        </div>
                    </div>

                    <div className="form-section">
                        <h4>Parent Details</h4>
                        <div className="details-grid">
                            <div className="detail-item">
                                <label>Parent Name:</label>
                                <span>{student.parent_name}</span>
                            </div>
                            <div className="detail-item">
                                <label>Parent Email:</label>
                                <span>{student.parent_email}</span>
                            </div>
                            <div className="detail-item">
                                <label>Parent Phone:</label>
                                <span>{student.parent_phone || 'N/A'}</span>
                            </div>
                        </div>
                    </div>
                </div>

                <div className="modal-actions">
                    <button className="btn-secondary" onClick={onClose}>Close</button>
                </div>
            </div>
        </div>
    );
};

export default ViewStudentModal;
