// lib/axios-instance.ts
import axios from 'axios'

const axiosInstance = axios.create({
  baseURL: process.env.FLASK_API_URL || 'http://localhost:5000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Request interceptor
axiosInstance.interceptors.request.use(
  (config) => {
    // You can add auth headers here if needed
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.message)
    return Promise.reject(error)
  }
)

export default axiosInstance