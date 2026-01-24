import React, { useEffect, useState, useCallback } from 'react';
import { notificationSummary } from '../api/notifications';

function NotificationsBell() {
  const [unread, setUnread] = useState(0);
  const user = JSON.parse(localStorage.getItem('user') || '{}');
  const staffId = user?.staff_id || user?.staff?.id;

  const loadUnread = useCallback(async () => {
    if (!staffId) { return; }
    try {
      const data = await notificationSummary({ staff_id: staffId });
      const summary = data.data || data || {};
      setUnread(summary.unread || 0);
    } catch (e) {
      // fail silently in nav
    }
  }, [staffId]);

  useEffect(() => {
    loadUnread();
    const interval = setInterval(loadUnread, 60000); // refresh every minute
    return () => clearInterval(interval);
  }, [loadUnread]);

  if (!staffId) return null;

  return (
    <a href="/dashboard#notifications" className="notif-bell" title="Notifications">
      <span className="bell">🔔</span>
      {unread > 0 && <span className="badge">{unread}</span>}
    </a>
  );
}

export default NotificationsBell;
