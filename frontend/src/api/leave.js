import client from './client';

export async function requestLeave(payload) {
  const res = await client.post('/leave/request', payload);
  return res.data;
}

export async function listLeaves(params) {
  const res = await client.get('/leave/requests', { params });
  return res.data;
}

export async function getLeave(leave_id) {
  const res = await client.get(`/leave/requests/${leave_id}`);
  return res.data;
}

export async function approveLeave(leave_id, payload) {
  const res = await client.post(`/leave/requests/${leave_id}/approve`, payload);
  return res.data;
}

export async function rejectLeave(leave_id, payload) {
  const res = await client.post(`/leave/requests/${leave_id}/reject`, payload);
  return res.data;
}

export async function cancelLeave(leave_id) {
  const res = await client.post(`/leave/requests/${leave_id}/cancel`);
  return res.data;
}

export async function requestPermission(payload) {
  const res = await client.post('/leave/permissions/request', payload);
  return res.data;
}

export async function listPermissions(params) {
  const res = await client.get('/leave/permissions', { params });
  return res.data;
}

export async function approvePermission(perm_id, payload) {
  const res = await client.post(`/leave/permissions/${perm_id}/approve`, payload);
  return res.data;
}

export async function rejectPermission(perm_id, payload) {
  const res = await client.post(`/leave/permissions/${perm_id}/reject`, payload);
  return res.data;
}

export async function leavesReport(params) {
  const res = await client.get('/leave/report/leaves', { params });
  return res.data;
}

export async function pendingApprovalsReport() {
  const res = await client.get('/leave/report/pending-approvals');
  return res.data;
}
