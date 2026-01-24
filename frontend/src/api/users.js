import client from './client';

export const getAllUsers = async (page = 1, search = '') => {
  const response = await client.get('/users', {
    params: { page, search }
  });
  return response.data.data;
};

export const getUserDetail = async (userId) => {
  const response = await client.get(`/users/${userId}`);
  return response.data.data;
};

export const createUser = async (userData) => {
  const response = await client.post('/users', userData);
  return response.data;
};

export const updateUser = async (userId, userData) => {
  const response = await client.put(`/users/${userId}`, userData);
  return response.data;
};

export const deleteUser = async (userId) => {
  const response = await client.delete(`/users/${userId}`);
  return response.data;
};

export const activateUser = async (userId) => {
  const response = await client.patch(`/users/${userId}/activate`);
  return response.data;
};

export const deactivateUser = async (userId) => {
  const response = await client.patch(`/users/${userId}/deactivate`);
  return response.data;
};

export const verifyUser = async (userId) => {
  const response = await client.patch(`/users/${userId}/verify`);
  return response.data;
};
