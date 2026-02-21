import React, { useState, useEffect } from 'react';
import { studentAPI } from '../api/api';

const StudentProfileModal = ({ isOpen, onClose, student, onUpdateSuccess }) => {
    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState({
        phone_number: '',
        parent_name: '',
        parent_email: '',
        parent_phone: ''
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        if (student) {
            setFormData({
                phone_number: student.phone_number || '',
                parent_name: student.parent_name || '',
                parent_email: student.parent_email || '',
                parent_phone: student.parent_phone || ''
            });
            setError('');
            setIsEditing(false); // Reset to view mode on open/student change
        }
    }, [student, isOpen]);

    if (!isOpen || !student) return null;

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleEditToggle = () => {
        setIsEditing(!isEditing);
        setError('');
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await studentAPI.updateStudentProfile(formData);
            alert('Profile updated successfully!');
            setIsEditing(false);
            if (onUpdateSuccess) onUpdateSuccess();
        } catch (err) {
            console.error("Update failed:", err);
            setError('Failed to update profile. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '600px' }}>
                <div className="modal-header">
                    <h2>{isEditing ? 'Edit Profile' : 'My Profile'}</h2>
                    <button onClick={onClose} className="close-btn">&times;</button>
                </div>

                <div className="modal-body">
                    {error && <div className="error-message">{error}</div>}

                    <form onSubmit={handleSubmit}>
                        {/* Read-Only Academic Section */}
                        <div className="form-section">
                            <h3 style={{ borderBottom: '1px solid #eee', paddingBottom: '10px', marginBottom: '15px' }}>Academic Details (Read-Only)</h3>
                            <div className="form-group-row">
                                <div className="form-group">
                                    <label>Register Number</label>
                                    <input type="text" value={student.register_number} disabled className="disabled-input" />
                                </div>
                                <div className="form-group">
                                    <label>Department</label>
                                    <input type="text" value={student.department} disabled className="disabled-input" />
                                </div>
                            </div>
                            <div className="form-group-row">
                                <div className="form-group">
                                    <label>Semester</label>
                                    <input type="text" value={student.semester} disabled className="disabled-input" />
                                </div>
                                <div className="form-group">
                                    <label>Email</label>
                                    <input type="text" value={student.user?.email || ''} disabled className="disabled-input" />
                                </div>
                            </div>
                        </div>

                        {/* Editable Personal & Parent Section */}
                        <div className="form-section" style={{ marginTop: '20px' }}>
                            <h3 style={{ borderBottom: '1px solid #eee', paddingBottom: '10px', marginBottom: '15px' }}>
                                Contact & Parent Details
                                {!isEditing && <span style={{ fontSize: '0.8em', fontWeight: 'normal', color: '#666', marginLeft: '10px' }}>(Editable)</span>}
                            </h3>

                            <div className="form-group">
                                <label>My Phone Number</label>
                                <input
                                    type="text"
                                    name="phone_number"
                                    value={formData.phone_number}
                                    onChange={handleChange}
                                    disabled={!isEditing}
                                    required
                                    className={!isEditing ? "disabled-input" : ""}
                                />
                            </div>

                            <div className="form-group">
                                <label>Parent Name</label>
                                <input
                                    type="text"
                                    name="parent_name"
                                    value={formData.parent_name}
                                    onChange={handleChange}
                                    disabled={!isEditing}
                                    required
                                    className={!isEditing ? "disabled-input" : ""}
                                />
                            </div>

                            <div className="form-group-row">
                                <div className="form-group">
                                    <label>Parent Email</label>
                                    <input
                                        type="email"
                                        name="parent_email"
                                        value={formData.parent_email}
                                        onChange={handleChange}
                                        disabled={!isEditing}
                                        required
                                        className={!isEditing ? "disabled-input" : ""}
                                    />
                                </div>
                                <div className="form-group">
                                    <label>Parent Phone</label>
                                    <input
                                        type="text"
                                        name="parent_phone"
                                        value={formData.parent_phone}
                                        onChange={handleChange}
                                        disabled={!isEditing}
                                        required
                                        className={!isEditing ? "disabled-input" : ""}
                                    />
                                </div>
                            </div>
                        </div>

                        <div className="modal-actions">
                            {!isEditing ? (
                                <button type="button" onClick={handleEditToggle} className="btn-primary">
                                    Edit Details
                                </button>
                            ) : (
                                <>
                                    <button type="button" onClick={handleEditToggle} className="btn-secondary" disabled={loading}>
                                        Cancel
                                    </button>
                                    <button type="submit" className="btn-primary" disabled={loading}>
                                        {loading ? 'Saving...' : 'Save Changes'}
                                    </button>
                                </>
                            )}
                            {/* Close button only if viewing */}
                            {!isEditing && (
                                <button type="button" onClick={onClose} className="btn-secondary">
                                    Close
                                </button>
                            )}
                        </div>
                    </form>
                </div>
            </div>
        </div>
    );
};

export default StudentProfileModal;
