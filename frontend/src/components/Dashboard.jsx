import React, { useState, useEffect } from 'react';
import { listStaff } from '../api/staff';
import { dailyReport } from '../api/reports';
import NotificationsPanel from './NotificationsPanel';

const Dashboard = () => {
  const [stats, setStats] = useState({
    totalStaff: 0,
    presentToday: 0,
    absentToday: 0,
    onTime: 0
  });
  const [recentAttendance, setRecentAttendance] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      const staffData = await listStaff();
      const today = new Date().toISOString().split('T')[0];
      const attendanceData = await dailyReport(today);

      const staffList = staffData.staff || staffData || [];
      const attendanceList = attendanceData.attendance || [];

      setStats({
        totalStaff: staffList.length || 0,
        presentToday: attendanceList.filter(a => a.check_in_time).length || 0,
        absentToday: (staffList.length || 0) - (attendanceList.filter(a => a.check_in_time).length || 0),
        onTime: attendanceList.filter(a => a.status === 'on_time').length || 0
      });

      setRecentAttendance(attendanceList);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching dashboard data:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="loading">Loading dashboard...</div>;
  }

  return (
    <div>
      <NotificationsPanel />
      <div className="stats-grid">
        <div className="stat-card">
          <h3>{stats.totalStaff}</h3>
          <p>Total Staff</p>
        </div>
        <div className="stat-card">
          <h3>{stats.presentToday}</h3>
          <p>Present Today</p>
        </div>
        <div className="stat-card">
          <h3>{stats.absentToday}</h3>
          <p>Absent Today</p>
        </div>
        <div className="stat-card">
          <h3>{stats.onTime}</h3>
          <p>On Time</p>
        </div>
      </div>

      <div className="card">
        <h2>Today's Attendance</h2>
        <div className="staff-list">
          {recentAttendance.length > 0 ? (
            <table>
              <thead>
                <tr>
                  <th>Staff Name</th>
                  <th>Check In</th>
                  <th>Check Out</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {recentAttendance.map((record, index) => (
                  <tr key={index}>
                    <td>{record.staff_name}</td>
                    <td>{record.check_in_time || '-'}</td>
                    <td>{record.check_out_time || '-'}</td>
                    <td style={{ 
                      color: record.status === 'on_time' ? 'green' : 
                             record.status === 'late' ? 'orange' : 'red'
                    }}>
                      {record.status?.toUpperCase()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>No attendance records for today</p>
          )}
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
