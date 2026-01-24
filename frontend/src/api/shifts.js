import client from './client';

export async function listShifts() {
  const res = await client.get('/shifts/');
  return res.data;
}

export async function createShift(payload) {
  const res = await client.post('/shifts/', payload);
  return res.data;
}

export async function getShift(shift_id) {
  const res = await client.get(`/shifts/${shift_id}`);
  return res.data;
}

export async function updateShift(shift_id, payload) {
  const res = await client.put(`/shifts/${shift_id}`, payload);
  return res.data;
}

export async function assignShiftToStaff(staff_id, payload) {
  const res = await client.post(`/shifts/staff/${staff_id}/assign`, payload);
  return res.data;
}

export async function getStaffCurrentShift(staff_id) {
  const res = await client.get(`/shifts/staff/${staff_id}/current`);
  return res.data;
}

export async function getStaffShiftHistory(staff_id) {
  const res = await client.get(`/shifts/staff/${staff_id}/history`);
  return res.data;
}

export async function recordAttendanceDetails(attendance_id, payload) {
  const res = await client.post(`/shifts/attendance/${attendance_id}/details`, payload);
  return res.data;
}

export async function tardinessReport(params) {
  const res = await client.get('/shifts/report/tardiness', { params });
  return res.data;
}

export async function overtimeReport(params) {
  const res = await client.get('/shifts/report/overtime', { params });
  return res.data;
}
