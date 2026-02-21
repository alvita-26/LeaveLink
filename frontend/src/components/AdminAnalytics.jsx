import React, { useState, useEffect } from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { leaveAPI } from '../api/api';
import '../styles/AdminDashboard.css';

const AdminAnalytics = () => {
    const [data, setData] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchStats();
    }, []);

    const fetchStats = async () => {
        try {
            setLoading(true);
            const response = await leaveAPI.getAdminDashboardStats();
            setData(response.data);
            setError(null);
        } catch (err) {
            console.error('Error fetching admin stats:', err);
            setError('Failed to load analytics data.');
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div className="analytics-loading">Loading Analytics...</div>;
    if (error) return <div className="analytics-error">{error}</div>;
    if (!data) return null;

    const chartData = [
        { name: 'Pending', value: data.status_breakdown.pending },
        { name: 'Approved', value: data.status_breakdown.approved },
        { name: 'Rejected', value: data.status_breakdown.rejected },
    ];

    const COLORS = ['#f59e0b', '#10b981', '#ef4444']; // Yellow, Green, Red

    return (
        <div className="admin-analytics">
            <div className="analytics-grid">
                <div className="analytics-card">
                    <div className="card-icon blue">👥</div>
                    <div className="card-content">
                        <h4>Total Students</h4>
                        <p>{data.total_students}</p>
                    </div>
                </div>
                <div className="analytics-card">
                    <div className="card-icon indigo">📄</div>
                    <div className="card-content">
                        <h4>Total Requests</h4>
                        <p>{data.total_leaves}</p>
                    </div>
                </div>
                <div className="analytics-card">
                    <div className="card-icon orange">⚠️</div>
                    <div className="card-content">
                        <h4>Frequent Absentee</h4>
                        <p className="small">{data.most_frequent_absentee.name}</p>
                        <span>({data.most_frequent_absentee.leave_count} Approved)</span>
                    </div>
                </div>
                <div className="analytics-card">
                    <div className="card-icon red">📉</div>
                    <div className="card-content">
                        <h4>Below 75% Attd.</h4>
                        <p>{data.below_75_count}</p>
                        <span>Students identified</span>
                    </div>
                </div>
            </div>

            <div className="analytics-charts">
                <div className="chart-card">
                    <h3>Leave Status Distribution</h3>
                    <div className="pie-chart-wrapper">
                        <ResponsiveContainer width="100%" height={300}>
                            <PieChart>
                                <Pie
                                    data={chartData}
                                    cx="50%"
                                    cy="50%"
                                    innerRadius={70}
                                    outerRadius={100}
                                    paddingAngle={5}
                                    dataKey="value"
                                    animationDuration={1500}
                                >
                                    {chartData.map((entry, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px', color: '#f8fafc' }}
                                    itemStyle={{ color: '#f8fafc' }}
                                />
                                <Legend />
                            </PieChart>
                        </ResponsiveContainer>
                    </div>
                </div>
            </div>
        </div>
    );
};

export default AdminAnalytics;
