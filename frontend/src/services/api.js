const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const TOKEN_KEY = 'campus_auth_token';

export function getAuthToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setAuthToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function clearAuthToken() {
  localStorage.removeItem(TOKEN_KEY);
}

async function apiRequest(path, options = {}) {
  const token = getAuthToken();
  const headers = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  };

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    const message = data?.detail || 'Request failed';
    throw new Error(Array.isArray(message) ? message[0]?.msg || 'Request failed' : message);
  }

  return data;
}

export async function registerUser({ name, email, password }) {
  const result = await apiRequest('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify({ name, email, password }),
  });
  setAuthToken(result.access_token);
  return result.user;
}

export async function loginUser({ email, password }) {
  const result = await apiRequest('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
  setAuthToken(result.access_token);
  return result.user;
}

export async function getCurrentUser() {
  return apiRequest('/api/auth/me');
}

export async function sendChatMessage(message) {
  return apiRequest('/api/chat', {
    method: 'POST',
    body: JSON.stringify({ message }),
  });
}

export async function getDashboardSummary() {
  return apiRequest('/api/dashboard/summary');
}
