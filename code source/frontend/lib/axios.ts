// lib/axios-instance.ts
import axios from 'axios'
import { getToken, handleUnauthorized } from './session'

const axiosInstance = axios.create({
  baseURL: process.env.FLASK_API_URL || 'http://localhost:5000/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  }
})

// Request interceptor: send the login token on every call
axiosInstance.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor: an expired or missing token sends the user back to login
axiosInstance.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.message)
    const url: string = error.config?.url ?? ''
    if (error.response?.status === 401 && !url.includes('/login')) {
      handleUnauthorized()
    }
    return Promise.reject(error)
  }
)

export default axiosInstance
