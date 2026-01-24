import client from './client';

export async function getPreferences(staff_id) {
  const res = await client.get(`/notifications/preferences/${staff_id}`);
  return res.data;
}

export async function updatePreferences(staff_id, payload) {
  const res = await client.put(`/notifications/preferences/${staff_id}`, payload);
  return res.data;
}

export async function sendNotification(payload) {
  const res = await client.post('/notifications/send', payload);
  return res.data;
}

export async function listNotifications(staff_id, params) {
  const res = await client.get(`/notifications/${staff_id}`, { params });
  return res.data;
}

export async function markAsRead(notif_id) {
  const res = await client.put(`/notifications/${notif_id}/read`);
  return res.data;
}

export async function markAllAsRead(staff_id) {
  const res = await client.put(`/notifications/${staff_id}/mark-all-read`);
  return res.data;
}

export async function deleteNotification(notif_id) {
  const res = await client.delete(`/notifications/${notif_id}`);
  return res.data;
}

export async function sendTardinessAlert(payload) {
  const res = await client.post('/notifications/alerts/tardiness', payload);
  return res.data;
}

export async function sendAbsenceAlert(payload) {
  const res = await client.post('/notifications/alerts/absence', payload);
  return res.data;
}

export async function sendRandomCheckAlert(payload) {
  const res = await client.post('/notifications/alerts/random-check', payload);
  return res.data;
}

export async function sendLeaveApprovalAlert(payload) {
  const res = await client.post('/notifications/alerts/leave-approval', payload);
  return res.data;
}

export async function notificationSummary(params) {
  const res = await client.get('/notifications/report/summary', { params });
  return res.data;
}
