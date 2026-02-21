import React, { useState, useEffect } from 'react';
import { studentAPI } from '../api/api';
import '../styles/Modal.css'; // Reusing existing modal styles

const EditStudentModal = ({ isOpen, onClose, student, onSuccess }) => {
    const [formData, setFormData] = useState({
        first_name: '',
        last_name: '',
        email: '',
        register_number: '',
        department: '',
        semester: '',
        phone_number: '',
        parent_name: '',
        parent_email: '',
        parent_phone: '',
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    useEffect(() => {
        if (student) {
            setFormData({
                first_name: student.user?.first_name || '',
                last_name: student.user?.last_name || '',
                email: student.user?.email || '',
                register_number: student.register_number || '',
                department: student.department || '',
                semester: student.semester || '',
                phone_number: student.phone_number || '',
                parent_name: student.parent_name || '',
                parent_email: student.parent_email || '',
                parent_phone: student.parent_phone || '',
            });
        }
    }, [student]);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            await studentAPI.updateStudent(student.id, {
                ...formData,
                semester: parseInt(formData.semester),
            });
            alert("Student profile updated successfully!");
            onSuccess();
        } catch (err) {
            console.error("FULL UPDATE ERROR:", err);
            console.error("ERROR DATA:", err.response?.data);

            let message = "Failed to update student.";
            if (err.response?.data) {
                const data = err.response.data;
                if (typeof data === 'string') {
                    if (data.includes('<!DOCTYPE html>') || data.includes('<html>')) {
                        message = "Server Error (500). Please check console for details.";
                    } else {
                        message = data;
                    }
                } else if (typeof data === 'object') {
                    // Check for nested errors from my new logging
                    if (data.error) {
                        message = data.error;
                    } else if (data.detail) {
                        message = data.detail;
                    } else {
                        // Flatten errors
                        const errors = [];
                        for (const key in data) {
                            const val = data[key];
                            const displayKey = key.charAt(0).toUpperCase() + key.slice(1);
                            errors.push(`${displayKey}: ${Array.isArray(val) ? val.join(', ') : val}`);
                        }
                        message = errors.join(' | ');
                    }
                }
            }
            alert("Error: " + message); // Adding alert to see if user sees it better
            setError(message);
        } finally {
            setLoading(false);
        }
    };

    if (!isOpen) return null;

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '600px' }}>
                <div className="modal-header">
                    <h3>Edit Student Profile</h3>
                    <button className="close-btn" onClick={onClose}>&times;</button>
                </div>

                <form onSubmit={handleSubmit} className="modal-body">
                    {error && <div className="error-message">{error}</div>}

                    <div className="form-section">
                        <h4>Personal Details</h4>
                        <div className="form-row">
                            <div className="form-group">
                                <label>First Name</label>
                                <input type="text" name="first_name" value={formData.first_name} onChange={handleChange} required />
                            </div>
                            <div className="form-group">
                                <label>Last Name</label>
                                <input type="text" name="last_name" value={formData.last_name} onChange={handleChange} required />
                            </div>
                        </div>
                        <div className="form-group">
                            <label>Email (Login)</label>
                            <input type="email" name="email" value={formData.email} onChange={handleChange} required />
                        </div>
                        <div className="form-group">
                            <label>Phone Number</label>
                            <input type="text" name="phone_number" value={formData.phone_number} onChange={handleChange} required />
                        </div>
                    </div>

                    <div className="form-section">
                        <h4>Academic Details</h4>
                        <div className="form-row">
                            <div className="form-group">
                                <label>Register Number</label>
                                <input type="text" name="register_number" value={formData.register_number} onChange={handleChange} required />
                            </div>
                            <div className="form-group">
                                <label>Department</label>
                                <select name="department" value={formData.department} onChange={handleChange} required>
                                    <option value="">Select Department</option>
                                    <option value="bca">BCA</option>
                                    <option value="bba">BBA</option>
                                    <option value="bcom">BCOM</option>
                                    <option value="bsw">BSW</option>
                                    <option value="bsc_maths">Bsc Maths</option>
                                    <option value="bsc_physics">Bsc Physics</option>
                                    <option value="bsc_economics">Bsc Economics</option>
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Semester</label>
                                <select name="semester" value={formData.semester} onChange={handleChange} required>
                                    <option value="">Select Semester</option>
                                    {[1, 2, 3, 4, 5, 6, 7, 8].map(s => (
                                        <option key={s} value={s}>Semester {s}</option>
                                    ))}
                                </select>
                            </div>
                        </div>
                    </div>

                    <div className="form-section">
                        <h4>Parent Details</h4>
                        <div className="form-group">
                            <label>Parent Name</label>
                            <input type="text" name="parent_name" value={formData.parent_name} onChange={handleChange} required />
                        </div>
                        <div className="form-group">
                            <label>Parent Email</label>
                            <input type="email" name="parent_email" value={formData.parent_email} onChange={handleChange} required />
                        </div>
                        <div className="form-group">
                            <label>Parent Phone</label>
                            <input type="text" name="parent_phone" value={formData.parent_phone} onChange={handleChange} />
                        </div>
                    </div>

                    <div className="modal-actions">
                        <button type="button" className="btn-secondary" onClick={onClose} disabled={loading}>Cancel</button>
                        <button type="submit" className="btn-primary" disabled={loading}>
                            {loading ? 'Saving...' : 'Save Changes'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default EditStudentModal;
