/**
 * API Client for Comic Book Sorter Backend
 */
import axios, { AxiosInstance, AxiosError } from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

export interface ScanRequest {
  path: string
  recursive?: boolean
  file_types?: string[]
}

export interface ScanResponse {
  files: string[]
  total_files: number
  message?: string
}

export interface GroupRequest {
  files: string[]
  algorithm: 'simple' | 'union_find' | 'word_based'
  threshold?: number
}

export interface GroupResponse {
  groups: Record<string, string[]>
  total_groups: number
  message?: string
}

export interface ConvertRequest {
  files: string[]
  target_format: 'cbz' | 'cbr' | 'pdf' | 'epub'
  preview?: boolean
}

export interface ConvertResponse {
  converted_files: string[]
  total_converted: number
  message?: string
}

export interface ConfigResponse {
  config: Record<string, any>
}

export interface OperationStatus {
  operation_id: string
  operation_type: string
  state: 'pending' | 'running' | 'completed' | 'failed'
  progress: number
  message: string
  created_at: string
  updated_at: string
  result?: any
  error?: string
}

export interface HealthResponse {
  status: string
  version: string
}

class ApiClient {
  private client: AxiosInstance

  constructor(baseURL: string = API_BASE_URL) {
    this.client = axios.create({
      baseURL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Add auth token if available
        const token = localStorage.getItem('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Handle unauthorized
          localStorage.removeItem('auth_token')
          window.location.href = '/login'
        }
        return Promise.reject(error)
      }
    )
  }

  // Health check
  async health(): Promise<HealthResponse> {
    const response = await this.client.get<HealthResponse>('/health')
    return response.data
  }

  // Scan operations
  async scan(request: ScanRequest): Promise<ScanResponse> {
    const response = await this.client.post<ScanResponse>('/scan', request)
    return response.data
  }

  // Group operations
  async group(request: GroupRequest): Promise<GroupResponse> {
    const response = await this.client.post<GroupResponse>('/group', request)
    return response.data
  }

  // Convert operations
  async convert(request: ConvertRequest): Promise<ConvertResponse> {
    const response = await this.client.post<ConvertResponse>('/convert', request)
    return response.data
  }

  // Configuration
  async getConfig(): Promise<ConfigResponse> {
    const response = await this.client.get<ConfigResponse>('/config')
    return response.data
  }

  async updateConfig(config: Record<string, any>): Promise<ConfigResponse> {
    const response = await this.client.post<ConfigResponse>('/config', { config })
    return response.data
  }

  // Operations
  async getOperations(): Promise<OperationStatus[]> {
    const response = await this.client.get<OperationStatus[]>('/status')
    return response.data
  }

  async getOperation(operationId: string): Promise<OperationStatus> {
    const response = await this.client.get<OperationStatus>(`/status/${operationId}`)
    return response.data
  }
}

// Export singleton instance
export const apiClient = new ApiClient()
export default apiClient
