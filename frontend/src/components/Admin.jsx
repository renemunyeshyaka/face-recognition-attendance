import React, { useEffect, useState, useCallback } from 'react';
import { getAllStaff, updateStaff, deleteStaff, activateStaff, deactivateStaff } from '../api/admin';
import { getAllUsers, updateUser, deleteUser, activateUser, deactivateUser, verifyUser } from '../api/users';
import '../styles/Admin.css';

export default function Admin() {
  // Shared state
  const [activeTab, setActiveTab] = useState('staff');
  
  // Staff state
  const [staff, setStaff] = useState([]);
  const [staffLoading, setStaffLoading] = useState(true);
  const [staffError, setStaffError] = useState(null);
  const [selectedStaff, setSelectedStaff] = useState(null);
  const [editMode, setEditMode] = useState(false);
  const [staffFormData, setStaffFormData] = useState({});
  const [staffSearchTerm, setStaffSearchTerm] = useState('');

  // User state
  const [users, setUsers] = useState([]);
  const [usersLoading, setUsersLoading] = useState(true);
  const [usersError, setUsersError] = useState(null);
  const [selectedUser, setSelectedUser] = useState(null);
  const [userEditMode, setUserEditMode] = useState(false);
  const [userFormData, setUserFormData] = useState({});
  const [userSearchTerm, setUserSearchTerm] = useState('');

  // Load staff data
  const loadStaffData = async () => {
    setStaffLoading(true);
    try {
      const staffData = await getAllStaff();
      setStaff(staffData);
      setStaffError(null);
    } catch (error) {
      console.error('Failed to load staff:', error);
      setStaffError('Failed to load staff data');
    } finally {
      setStaffLoading(false);
    }
  };

  // Load users data
  const loadUsersData = useCallback(async () => {
    setUsersLoading(true);
    try {
      const usersData = await getAllUsers(1, userSearchTerm);
      setUsers(usersData);
      setUsersError(null);
    } catch (error) {
      console.error('Failed to load users:', error);
      setUsersError('Failed to load users data');
    } finally {
      setUsersLoading(false);
    }
  }, [userSearchTerm]);

  useEffect(() => {
    if (activeTab === 'staff') {
      loadStaffData();
    } else {
      loadUsersData();
    }
  }, [activeTab, loadUsersData]);

  // ===== STAFF HANDLERS =====
  const handleEditStaff = (staffMember) => {
    setSelectedStaff(staffMember);
    setStaffFormData({
      first_name: staffMember.first_name,
      last_name: staffMember.last_name,
      email: staffMember.email,
      phone: staffMember.phone,
      daily_salary: staffMember.daily_salary
    });
    setEditMode(true);
  };

  const handleSaveStaff = async () => {
    try {
      await updateStaff(selectedStaff.id, staffFormData);
      setStaff(staff.map(s =>
        s.id === selectedStaff.id ? { ...s, ...staffFormData } : s
      ));
      setEditMode(false);
      setSelectedStaff(null);
    } catch (error) {
      alert('Failed to update staff: ' + error.message);
    }
  };

  const handleDeleteStaff = async (staffMember) => {
    if (window.confirm(`Delete ${staffMember.first_name} ${staffMember.last_name}?`)) {
      try {
        await deleteStaff(staffMember.id);
        setStaff(staff.filter(s => s.id !== staffMember.id));
      } catch (error) {
        alert('Failed to delete staff: ' + error.message);
      }
    }
  };

  const handleToggleStaffStatus = async (staffMember) => {
    try {
      staffMember.is_active
        ? await deactivateStaff(staffMember.id)
        : await activateStaff(staffMember.id);
      setStaff(staff.map(s =>
        s.id === staffMember.id ? { ...s, is_active: !s.is_active } : s
      ));
    } catch (error) {
      alert('Failed to update status: ' + error.message);
    }
  };

  const handleStaffInputChange = (e) => {
    const { name, value } = e.target;
    setStaffFormData({
      ...staffFormData,
      [name]: value
    });
  };

  const filteredStaff = staff.filter(s =>
    `${s.first_name} ${s.last_name}`.toLowerCase().includes(staffSearchTerm.toLowerCase()) ||
    s.email.toLowerCase().includes(staffSearchTerm.toLowerCase())
  );

  // ===== USER HANDLERS =====
  const handleEditUser = (user) => {
    setSelectedUser(user);
    setUserFormData({
      email: user.email
    });
    setUserEditMode(true);
  };

  const handleSaveUser = async () => {
    try {
      await updateUser(selectedUser.id, userFormData);
      setUsers(users.map(u =>
        u.id === selectedUser.id ? { ...u, ...userFormData } : u
      ));
      setUserEditMode(false);
      setSelectedUser(null);
    } catch (error) {
      alert('Failed to update user: ' + error.message);
    }
  };

  const handleDeleteUser = async (user) => {
    if (window.confirm(`Delete user ${user.email}?`)) {
      try {
        await deleteUser(user.id);
        setUsers(users.filter(u => u.id !== user.id));
      } catch (error) {
        alert('Failed to delete user: ' + error.message);
      }
    }
  };

  const handleToggleUserStatus = async (user) => {
    try {
      user.is_active
        ? await deactivateUser(user.id)
        : await activateUser(user.id);
      setUsers(users.map(u =>
        u.id === user.id ? { ...u, is_active: !u.is_active } : u
      ));
    } catch (error) {
      alert('Failed to update status: ' + error.message);
    }
  };

  const handleVerifyUser = async (user) => {
    try {
      await verifyUser(user.id);
      setUsers(users.map(u =>
        u.id === user.id ? { ...u, is_verified: true } : u
      ));
    } catch (error) {
      alert('Failed to verify user: ' + error.message);
    }
  };

  const handleUserInputChange = (e) => {
    const { name, value } = e.target;
    setUserFormData({
      ...userFormData,
      [name]: value
    });
  };

  const filteredUsers = users.filter(u =>
    u.email.toLowerCase().includes(userSearchTerm.toLowerCase())
  );

  return (
    <div className="admin-container">
      {/* Tab Navigation */}
      <div className="admin-tabs">
        <button
          className={`tab-btn ${activeTab === 'staff' ? 'active' : ''}`}
          onClick={() => setActiveTab('staff')}
        >
          Staff Management
        </button>
        <button
          className={`tab-btn ${activeTab === 'users' ? 'active' : ''}`}
          onClick={() => setActiveTab('users')}
        >
          User Management
        </button>
      </div>

      {/* ===== STAFF TAB ===== */}
      {activeTab === 'staff' && (
        <>
          <div className="admin-header">
            <h2>Staff Management</h2>
            <p>Total Staff: {staff.length}</p>
          </div>

          {staffError && <div className="error-message">{staffError}</div>}

          <div className="admin-controls">
            <input
              type="text"
              placeholder="Search staff by name or email..."
              value={staffSearchTerm}
              onChange={(e) => setStaffSearchTerm(e.target.value)}
              className="search-input"
            />
            <button onClick={loadStaffData} className="refresh-btn">Refresh</button>
          </div>

          {staffLoading ? (
            <div className="loading">Loading staff...</div>
          ) : (
            <>
              {/* Edit Panel */}
              {editMode && selectedStaff && (
                <div className="edit-panel">
                  <h3>Edit Staff: {selectedStaff.first_name} {selectedStaff.last_name}</h3>
                  <div className="form-group">
                    <label>First Name</label>
                    <input
                      type="text"
                      name="first_name"
                      value={staffFormData.first_name || ''}
                      onChange={handleStaffInputChange}
                    />
                  </div>
                  <div className="form-group">
                    <label>Last Name</label>
                    <input
                      type="text"
                      name="last_name"
                      value={staffFormData.last_name || ''}
                      onChange={handleStaffInputChange}
                    />
                  </div>
                  <div className="form-group">
                    <label>Email</label>
                    <input
                      type="email"
                      name="email"
                      value={staffFormData.email || ''}
                      onChange={handleStaffInputChange}
                    />
                  </div>
                  <div className="form-group">
                    <label>Phone</label>
                    <input
                      type="tel"
                      name="phone"
                      value={staffFormData.phone || ''}
                      onChange={handleStaffInputChange}
                    />
                  </div>
                  <div className="form-group">
                    <label>Daily Salary</label>
                    <input
                      type="number"
                      name="daily_salary"
                      value={staffFormData.daily_salary || ''}
                      onChange={handleStaffInputChange}
                    />
                  </div>
                  <div className="edit-buttons">
                    <button onClick={handleSaveStaff} className="save-btn">Save</button>
                    <button onClick={() => setEditMode(false)} className="cancel-btn">Cancel</button>
                  </div>
                </div>
              )}

              {/* Staff Table */}
              <div className="staff-table-wrapper">
                <table className="staff-table">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Phone</th>
                      <th>Identity Card</th>
                      <th>Daily Salary</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredStaff.length > 0 ? (
                      filteredStaff.map((staffMember) => (
                        <tr key={staffMember.id} className={!staffMember.is_active ? 'inactive-row' : ''}>
                          <td>{staffMember.first_name} {staffMember.last_name}</td>
                          <td>{staffMember.email}</td>
                          <td>{staffMember.phone || '-'}</td>
                          <td>{staffMember.identity_card || '-'}</td>
                          <td>${staffMember.daily_salary || 0}</td>
                          <td>
                            <span className={`status-badge ${staffMember.is_active ? 'active' : 'inactive'}`}>
                              {staffMember.is_active ? 'Active' : 'Inactive'}
                            </span>
                          </td>
                          <td>
                            <div className="action-buttons">
                              <button onClick={() => handleEditStaff(staffMember)} className="btn-edit">Edit</button>
                              <button
                                onClick={() => handleToggleStaffStatus(staffMember)}
                                className={`btn-toggle ${staffMember.is_active ? 'deactivate' : 'activate'}`}
                              >
                                {staffMember.is_active ? 'Deactivate' : 'Activate'}
                              </button>
                              <button onClick={() => handleDeleteStaff(staffMember)} className="btn-delete">Delete</button>
                            </div>
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr><td colSpan="7" className="empty-row">No staff found</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </>
      )}

      {/* ===== USERS TAB ===== */}
      {activeTab === 'users' && (
        <>
          <div className="admin-header">
            <h2>User Management</h2>
            <p>Total Users: {users.length}</p>
          </div>

          {usersError && <div className="error-message">{usersError}</div>}

          <div className="admin-controls">
            <input
              type="text"
              placeholder="Search users by email..."
              value={userSearchTerm}
              onChange={(e) => setUserSearchTerm(e.target.value)}
              className="search-input"
            />
            <button onClick={loadUsersData} className="refresh-btn">Refresh</button>
          </div>

          {usersLoading ? (
            <div className="loading">Loading users...</div>
          ) : (
            <>
              {/* User Edit Panel */}
              {userEditMode && selectedUser && (
                <div className="edit-panel">
                  <h3>Edit User: {selectedUser.email}</h3>
                  <div className="form-group">
                    <label>Email</label>
                    <input
                      type="email"
                      name="email"
                      value={userFormData.email || ''}
                      onChange={handleUserInputChange}
                    />
                  </div>
                  <div className="edit-buttons">
                    <button onClick={handleSaveUser} className="save-btn">Save</button>
                    <button onClick={() => setUserEditMode(false)} className="cancel-btn">Cancel</button>
                  </div>
                </div>
              )}

              {/* Users Table */}
              <div className="staff-table-wrapper">
                <table className="staff-table">
                  <thead>
                    <tr>
                      <th>Email</th>
                      <th>Linked Staff</th>
                      <th>Verified</th>
                      <th>Active</th>
                      <th>Created</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredUsers.length > 0 ? (
                      filteredUsers.map((user) => (
                        <tr key={user.id} className={!user.is_active ? 'inactive-row' : ''}>
                          <td>{user.email}</td>
                          <td>{user.staff_name || '-'}</td>
                          <td>
                            <span className={`status-badge ${user.is_verified ? 'active' : 'inactive'}`}>
                              {user.is_verified ? 'Yes' : 'No'}
                            </span>
                          </td>
                          <td>
                            <span className={`status-badge ${user.is_active ? 'active' : 'inactive'}`}>
                              {user.is_active ? 'Yes' : 'No'}
                            </span>
                          </td>
                          <td>{new Date(user.created_at).toLocaleDateString()}</td>
                          <td>
                            <div className="action-buttons">
                              <button onClick={() => handleEditUser(user)} className="btn-edit">Edit</button>
                              {!user.is_verified && (
                                <button onClick={() => handleVerifyUser(user)} className="btn-verify">Verify</button>
                              )}
                              <button
                                onClick={() => handleToggleUserStatus(user)}
                                className={`btn-toggle ${user.is_active ? 'deactivate' : 'activate'}`}
                              >
                                {user.is_active ? 'Deactivate' : 'Activate'}
                              </button>
                              <button onClick={() => handleDeleteUser(user)} className="btn-delete">Delete</button>
                            </div>
                          </td>
                        </tr>
                      ))
                    ) : (
                      <tr><td colSpan="6" className="empty-row">No users found</td></tr>
                    )}
                  </tbody>
                </table>
              </div>
            </>
          )}
        </>
      )}
    </div>
  );
}
