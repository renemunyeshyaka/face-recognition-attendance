import React, { useEffect, useState, useCallback } from 'react';
import { listNotifications, markAsRead, markAllAsRead, deleteNotification } from '../api/notifications';

function NotificationsPanel() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const staffId = user?.staff_id || user?.staff?.id;

  const loadNotifications = useCallback(async () => {
    if (!staffId) { setLoading(false); return; }
    setLoading(true);
    try {
      const data = await listNotifications(staffId, { unread_only: false, limit: 20 });
      setNotifications(data.data || data || []);
      setError('');
    } catch (e) {
      setError(e.response?.data?.error || e.message);
    }
    setLoading(false);
  }, [staffId]);

  useEffect(() => {
    loadNotifications();
    // Optionally poll every few minutes
    const interval = setInterval(loadNotifications, 120000);
    return () => clearInterval(interval);
  }, [loadNotifications]);

  if (!staffId) return null;

  return (
    <div id="notifications" className="card" style={{ marginBottom: '1.5rem' }}>
      <h2>Notifications</h2>
      {loading && <p>Loading notifications...</p>}
      {error && <div className="alert alert-error">{error}</div>}
      {!loading && notifications.length === 0 && <p>No notifications</p>}

      {!loading && notifications.length > 0 && (
        <div>
          <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.75rem' }}>
            <button className="secondary" onClick={async () => { await markAllAsRead(staffId); loadNotifications(); }}>
              Mark All Read
            </button>
            <button onClick={loadNotifications}>Refresh</button>
          </div>
          <table>
            <thead>
              <tr>
                <th>Type</th>
                <th>Title</th>
                <th>Message</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {notifications.map(n => (
                <tr key={n.id}>
                  <td>{n.notification_type}</td>
                  <td>{n.title}</td>
                  <td>{n.message}</td>
                  <td>{n.is_read ? 'Read' : 'Unread'}</td>
                  <td style={{ display: 'flex', gap: '0.5rem' }}>
                    {!n.is_read && (
                      <button className="success" onClick={async () => { await markAsRead(n.id); loadNotifications(); }}>
                        Mark Read
                      </button>
                    )}
                    <button className="secondary" onClick={async () => { await deleteNotification(n.id); loadNotifications(); }}>
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export default NotificationsPanel;
