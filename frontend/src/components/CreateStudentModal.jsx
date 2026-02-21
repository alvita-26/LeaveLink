import React, { useState } from 'react';
import { studentAPI } from '../api/api';
import '../styles/Modal.css';

const CreateStudentModal = ({ isOpen, onClose, onSuccess }) => {
    const [formData, setFormData] = useState({
        email: '',
        first_name: '',
        last_name: '',
        register_number: '',
        phone_number: '',
        department: '',
        semester: '1',
        parent_name: '',
        parent_email: '',
        parent_phone: '',
        temporary_password: ''
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    if (!isOpen) return null;

    const handleChange = (e) => {
        setFormData({ ...formData, [e.target.name]: e.target.value });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        setError('');

        try {
            // Mapping temporary_password to password for the API
            const { temporary_password, ...rest } = formData;
            await studentAPI.adminCreateStudent({ ...rest, password: temporary_password });
            alert("Student account created successfully!");
            onSuccess();
            onClose();
        } catch (err) {
            console.error("Error creating student:", err);
            const backendError = err.response?.data;
            let message = "Failed to create student. Enter all required fields correctly.";

            if (backendError) {
                if (typeof backendError === 'object') {
                    message = Object.entries(backendError)
                        .map(([key, val]) => `${key}: ${Array.isArray(val) ? val.join(', ') : val}`)
                        .join(' | ');
                } else {
                    message = backendError;
                }
            }
            setError(message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-overlay">
            <div className="modal-content" style={{ maxWidth: '600px' }}>
                <div className="modal-header">
                    <h2 style={{ color: 'white' }}>Create New Student</h2>
                    <button className="close-btn" onClick={onClose}>&times;</button>
                </div>
                <form onSubmit={handleSubmit}>
                    <div className="modal-body" style={{ maxHeight: '70vh', overflowY: 'auto' }}>
                        {error && <div className="error-message" style={{ color: 'red', marginBottom: '15px' }}>{error}</div>}

                        <div className="form-grid" style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '15px' }}>
                            <div className="form-group">
                                <label>First Name</label>
                                <input name="first_name" value={formData.first_name} onChange={handleChange} required placeholder="First name" />
                            </div>
                            <div className="form-group">
                                <label>Last Name</label>
                                <input name="last_name" value={formData.last_name} onChange={handleChange} required placeholder="Last name" />
                            </div>
                            <div className="form-group" style={{ gridColumn: 'span 2' }}>
                                <label>Email (Login Username)</label>
                                <input type="email" name="email" value={formData.email} onChange={handleChange} required placeholder="student@example.com" />
                            </div>
                            <div className="form-group" style={{ gridColumn: 'span 2' }}>
                                <label>Temporary Password</label>
                                <input type="password" name="temporary_password" value={formData.temporary_password} onChange={handleChange} required placeholder="Min 6 characters" />
                            </div>
                            <div className="form-group">
                                <label>Register Number</label>
                                <input name="register_number" value={formData.register_number} onChange={handleChange} required placeholder="e.g. REG123" />
                            </div>
                            <div className="form-group">
                                <label>Department</label>
                                <select name="department" value={formData.department} onChange={handleChange} required>
                                    <option value="">Select Dept</option>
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
                                    {[1, 2, 3, 4, 5, 6, 7, 8].map(s => <option key={s} value={s}>{s}</option>)}
                                </select>
                            </div>
                            <div className="form-group">
                                <label>Student Phone Number</label>
                                <input name="phone_number" value={formData.phone_number} onChange={handleChange} required placeholder="Student's contact" />
                            </div>
                            <div className="form-group" style={{ gridColumn: 'span 2' }}>
                                <hr />
                                <label>Parent Name</label>
                                <input name="parent_name" value={formData.parent_name} onChange={handleChange} required placeholder="Parent/Guardian Name" />
                            </div>
                            <div className="form-group">
                                <label>Parent Email</label>
                                <input type="email" name="parent_email" value={formData.parent_email} onChange={handleChange} required placeholder="For notifications" />
                            </div>
                            <div className="form-group">
                                <label>Parent Phone</label>
                                <input name="parent_phone" value={formData.parent_phone} onChange={handleChange} placeholder="Parent contact (optional)" />
                            </div>
                        </div>
                    </div>
                    <div className="modal-footer">
                        <button type="button" className="btn-secondary" onClick={onClose} disabled={loading}>Cancel</button>
                        <button type="submit" className="btn-primary" disabled={loading} style={{ backgroundColor: '#2ecc71' }}>
                            {loading ? 'Creating...' : 'Create Student'}
                        </button>
                    </div>
                </form>
            </div>
        </div>
    );
};

export default CreateStudentModal;
