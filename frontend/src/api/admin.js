import client from './client';

export async function getAllStaff() {
  const res = await client.get('/staff');
  return res.data;
}

export async function getStaffDetail(staffId) {
  const res = await client.get(`/staff/${staffId}`);
  return res.data;
}

export async function updateStaff(staffId, data) {
  const res = await client.put(`/staff/${staffId}`, data);
  return res.data;
}

export async function deleteStaff(staffId) {
  const res = await client.delete(`/staff/${staffId}`);
  return res.data;
}

export async function getAllRoles() {
  const res = await client.get('/roles');
  return res.data;
}

export async function assignRoleToStaff(staffId, roleId) {
  const res = await client.post(`/staff/${staffId}/role`, { role_id: roleId });
  return res.data;
}

export async function getStaffRole(staffId) {
  const res = await client.get(`/staff/${staffId}/role`);
  return res.data;
}

export async function deactivateStaff(staffId) {
  const res = await client.patch(`/staff/${staffId}/deactivate`);
  return res.data;
}

export async function activateStaff(staffId) {
  const res = await client.patch(`/staff/${staffId}/activate`);
  return res.data;
}
