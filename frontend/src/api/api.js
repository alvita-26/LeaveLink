import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api/student';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('authToken');
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  console.log('[API] Request:', {
    method: config.method.toUpperCase(),
    url: config.url,
    hasToken: !!token,
    tokenPrefix: token ? token.substring(0, 20) : 'none',
  });
  return config;
});

// Handle response errors
api.interceptors.response.use(
  (response) => {
    console.log('[API] Response:', {
      status: response.status,
      url: response.config.url,
      dataLength: response.data ? Object.keys(response.data).length : 0,
    });
    return response;
  },
  (error) => {
    console.error('[API] Error Response:', {
      status: error.response?.status,
      statusText: error.response?.statusText,
      url: error.config?.url,
      data: error.response?.data,
      message: error.message,
      code: error.code,
    });

    if (error.response?.status === 401) {
      // Only auto-logout if it's not a login attempt
      if (!error.config?.url?.includes('/login/')) {
        console.log('[API] 401 Unauthorized - clearing auth');
        localStorage.removeItem('authToken');
        localStorage.removeItem('user');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data) => {
    console.log('[AUTH API] Registering user:', data.email);
    return api.post('/register/', data);
  },
  login: (data) => {
    console.log('[AUTH API] Logging in user:', data.email);
    return api.post('/login/', data);
  },
};

export const studentAPI = {
  getProfile: () => api.get('/students/me/'),
  getAllStudents: () => api.get('/students/'),
  getStudent: (id) => api.get(`/students/${id}/`),
  updateStudent: (id, data) => api.patch(`/students/${id}/`, data),
  deleteStudent: (id) => api.delete(`/students/${id}/`),
  updateStudentProfile: (data) => api.patch('/students/me/', data),

  // New institutional model endpoints
  adminCreateStudent: (data) => api.post('/students/create_student/', data),
  adminResetPassword: (id, password) => api.post(`/students/${id}/reset_password/`, { password }),
  changePassword: (data) => api.post('/students/change_password/', data),

  // PDF download endpoints
  downloadAttendancePDF: () => api.get('/students/attendance_pdf/', { responseType: 'blob' }),
  adminDownloadAttendancePDF: (id) => api.get(`/students/${id}/student_attendance_pdf/`, { responseType: 'blob' }),
};

export const leaveAPI = {
  // Student endpoints
  getMyLeaves: () => api.get('/leaves/my_leaves/'),
  createLeave: (data) => {
    console.log('[LEAVE API] Creating leave');
    // If data is FormData, axios handles headers automatically
    return api.post('/leaves/', data, {
      headers: data instanceof FormData ? { 'Content-Type': 'multipart/form-data' } : {}
    });
  },
  getSummary: () => api.get('/leaves/summary/'),
  getAttendanceSummary: () => api.get('/attendance-summary/'),
  getLeaveCalendar: () => api.get('/leave-calendar/'),
  getAdminDashboardStats: () => api.get('/admin/dashboard-stats/'),
  // Admin endpoints
  getStats: () => {
    console.log('[LEAVE API] Fetching stats');
    return api.get('/leaves/stats/');
  },
  getAdminStats: () => {
    console.log('[LEAVE API] Fetching admin stats');
    return api.get('/leaves/stats/');
  },
  getAllLeaves: () => {
    console.log('[LEAVE API] Fetching all leaves');
    return api.get('/leaves/all_leaves/');
  },
  getAdminLeaves: () => {
    console.log('[LEAVE API] Fetching admin leaves');
    return api.get('/leaves/all_leaves/');
  },
  adminApprove: (id, remarks) => {
    console.log('[LEAVE API] Approving leave:', id);
    return api.post(`/leaves/${id}/admin_approve/`, { remarks });
  },
  approveLeave: (id, remarks) => {
    console.log('[LEAVE API] Approving leave:', id);
    return api.post(`/leaves/${id}/admin_approve/`, { remarks });
  },
  adminReject: (id, remarks) => {
    console.log('[LEAVE API] Rejecting leave:', id);
    return api.post(`/leaves/${id}/admin_reject/`, { remarks });
  },
  rejectLeave: (id, remarks) => {
    console.log('[LEAVE API] Rejecting leave:', id);
    return api.post(`/leaves/${id}/admin_reject/`, { remarks });
  },

  // Filter endpoints
  filterByDepartment: (dept) => {
    console.log('[LEAVE API] Filtering by department:', dept);
    return api.get('/leaves/filter_by_department/', { params: { department: dept } });
  },
  filterBySemester: (sem) => {
    console.log('[LEAVE API] Filtering by semester:', sem);
    return api.get('/leaves/filter_by_semester/', { params: { semester: sem } });
  },
  filterByStatus: (status) => {
    console.log('[LEAVE API] Filtering by status:', status);
    return api.get('/leaves/filter_by_status/', { params: { status } });
  },
};

export default api;
