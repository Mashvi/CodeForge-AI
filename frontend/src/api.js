
const API_BASE_URL = 'http://127.0.0.1:8000'

// Login
export async function loginUser(email, password) {
  const formData = new URLSearchParams()
  formData.append('username', email)
  formData.append('password', password)

  const response = await fetch(`${API_BASE_URL}/login`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: formData,
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.detail || 'Login failed')
  }

  localStorage.setItem('access_token', data.access_token)
  return data
}

// General API request
export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem('access_token')

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      ...(options.body && !(options.body instanceof FormData)
        ? { 'Content-Type': 'application/json' }
        : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({}))
    throw new Error(error.detail || `API Error: ${response.status}`)
  }

  if (response.status === 204) return null

  return response.json()
}

// Get current user
export async function getCurrentUser() {
  return apiRequest('/me')
}

// Get repositories
export async function getRepositories() {
  return apiRequest('/repositories')
}

// Get reviews
export async function getReviews() {
  return apiRequest('/reviews')
}

// Generate a new AI code review
export async function createCodeReview(repositoryId, fileName, code) {
  return apiRequest('/review', {
    method: 'POST',
    body: JSON.stringify({
      repository_id: repositoryId,
      file_name: fileName,
      code: code,
    }),
  })
}

// Logout
export function logoutUser() {
  localStorage.removeItem('access_token')
}
