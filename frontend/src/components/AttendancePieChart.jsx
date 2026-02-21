import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { leaveAPI } from '../api/api';
import '../styles/Dashboard.css';

const AttendancePieChart = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchAttendance();
    }, []);

    const fetchAttendance = async () => {
        try {
            setLoading(true);
            const response = await leaveAPI.getAttendanceSummary();
            setData(response.data);
            setError(null);
        } catch (err) {
            console.error('Error fetching attendance summary:', err);
            // Don't show error if it's just student profile not found (likely newly registered)
            if (err.response?.status === 404) {
                setData({ total_days: 1, present_days: 1, absent_days: 0 });
            } else {
                setError('Failed to load attendance data.');
            }
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div className="loading-small">Loading chart...</div>;
    if (error) return <div className="error-small">{error}</div>;
    if (!data || data.total_days === 0) return <div className="no-data">No attendance records available for current period.</div>;

    const chartData = [
        { name: 'Present', value: data.present_days },
        { name: 'Absent', value: data.absent_days },
    ];

    const COLORS = ['#10b981', '#ef4444']; // Green for Present, Red for Absent

    return (
        <div className="attendance-card">
            <h3>Attendance Overview</h3>
            <div className="attendance-info">
                <span className="total-days">Total Academic Days: <strong>{data.total_days}</strong></span>
            </div>
            <div className="chart-container">
                <ResponsiveContainer width="100%" height={250}>
                    <PieChart>
                        <Pie
                            data={chartData}
                            cx="50%"
                            cy="50%"
                            innerRadius={60}
                            outerRadius={80}
                            paddingAngle={5}
                            dataKey="value"
                            animationDuration={1000}
                        >
                            {chartData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                            ))}
                        </Pie>
                        <Tooltip
                            contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f8fafc' }}
                            itemStyle={{ color: '#f8fafc' }}
                        />
                        <Legend verticalAlign="bottom" height={36} />
                    </PieChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
};

export default AttendancePieChart;
