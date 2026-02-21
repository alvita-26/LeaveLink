import React, { useState, useEffect } from 'react';
import FullCalendar from '@fullcalendar/react';
import dayGridPlugin from '@fullcalendar/daygrid';
import interactionPlugin from '@fullcalendar/interaction';
import { leaveAPI } from '../api/api';
import '../styles/Dashboard.css';

const LeaveCalendar = () => {
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        fetchCalendarData();
    }, []);

    const fetchCalendarData = async () => {
        try {
            setLoading(true);
            const response = await leaveAPI.getLeaveCalendar();

            // Map status to colors
            const formattedEvents = response.data.map(event => ({
                ...event,
                backgroundColor: event.status === 'approved' ? '#ef4444' : '#f59e0b', // Red for approved, Yellow for pending
                borderColor: event.status === 'approved' ? '#dc2626' : '#d97706',
                textColor: '#ffffff'
            }));

            setEvents(formattedEvents);
            setError(null);
        } catch (err) {
            console.error('Error fetching calendar data:', err);
            setError('Failed to load calendar events.');
        } finally {
            setLoading(false);
        }
    };

    const handleEventClick = (info) => {
        const { event } = info;
        const reason = event.extendedProps.reason || 'No reason provided';
        const type = event.extendedProps.type || 'Leave';
        const status = event.extendedProps.status;

        alert(`${type.toUpperCase()} (${status.toUpperCase()})\nReason: ${reason}`);
    };

    if (loading) return <div className="loading-small">Loading calendar...</div>;
    if (error) return <div className="error-small">{error}</div>;

    return (
        <div className="calendar-card">
            <h3>Leave Calendar</h3>
            <div className="calendar-container">
                <FullCalendar
                    plugins={[dayGridPlugin, interactionPlugin]}
                    initialView="dayGridMonth"
                    events={events}
                    eventClick={handleEventClick}
                    headerToolbar={{
                        left: 'prev,next today',
                        center: 'title',
                        right: 'dayGridMonth'
                    }}
                    height="auto"
                    aspectRatio={1.5}
                    themeSystem="standard"
                />
            </div>
            <div className="calendar-legend">
                <div className="legend-item"><span className="dot approved"></span> Approved</div>
                <div className="legend-item"><span className="dot pending"></span> Pending</div>
            </div>
        </div>
    );
};

export default LeaveCalendar;
