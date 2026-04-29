import {
  ApiResponse,
  Session,
  SessionCreate,
  SessionListParams,
  Patient,
  PatientCreate,
  PatientListParams,
  Note,
  Delivery,
  PracticeSettings,
  SendRequest,
  AudioUploadResponse,
} from '@/types'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/v1'
const API_KEY = process.env.NEXT_PUBLIC_API_KEY || ''

class WellQApi {
  private async request<T>(
    path: string,
    options?: RequestInit
  ): Promise<T> {
    const url = `${API_URL}${path}`
    const headers = new Headers(options?.headers || {})

    if (!headers.has('Content-Type') && options?.body) {
      headers.set('Content-Type', 'application/json')
    }

    headers.set('X-API-Key', API_KEY)

    const response = await fetch(url, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({
        error: { code: 'UNKNOWN_ERROR', message: 'An unknown error occurred' },
      }))
      throw new Error(error.error?.message || `API error: ${response.status}`)
    }

    return response.json()
  }

  // Sessions
  async createSession(data: SessionCreate): Promise<Session> {
    const response = await this.request<ApiResponse<Session>>(
      '/sessions',
      {
        method: 'POST',
        body: JSON.stringify(data),
      }
    )
    return response.data
  }

  async getSessions(
    params?: SessionListParams
  ): Promise<{ data: Session[]; total: number }> {
    const queryParams = new URLSearchParams()
    if (params?.page) queryParams.set('page', String(params.page))
    if (params?.limit) queryParams.set('limit', String(params.limit))
    if (params?.state) queryParams.set('state', params.state)
    if (params?.patient_id) queryParams.set('patient_id', params.patient_id)

    const query = queryParams.toString()
    const response = await this.request<ApiResponse<Session[]>>(
      `/sessions${query ? '?' + query : ''}`
    )
    return {
      data: response.data,
      total: response.meta?.total || 0,
    }
  }

  async getSession(sessionId: string): Promise<Session> {
    const response = await this.request<ApiResponse<Session>>(
      `/sessions/${sessionId}`
    )
    return response.data
  }

  async updateSession(
    sessionId: string,
    data: Partial<SessionCreate>
  ): Promise<Session> {
    const response = await this.request<ApiResponse<Session>>(
      `/sessions/${sessionId}`,
      {
        method: 'PATCH',
        body: JSON.stringify(data),
      }
    )
    return response.data
  }

  async cancelSession(sessionId: string): Promise<void> {
    await this.request(`/sessions/${sessionId}/cancel`, {
      method: 'POST',
    })
  }

  // Audio
  async uploadAudio(
    sessionId: string,
    file: File,
    language?: string
  ): Promise<AudioUploadResponse> {
    const formData = new FormData()
    formData.append('file', file)
    if (language) formData.append('language', language)

    const headers = new Headers()
    headers.set('X-API-Key', API_KEY)

    const response = await fetch(`${API_URL}/sessions/${sessionId}/audio`, {
      method: 'POST',
      headers,
      body: formData,
    })

    if (!response.ok) {
      throw new Error(`Failed to upload audio: ${response.statusText}`)
    }

    const data = await response.json()
    return data.data
  }

  async retryAudio(sessionId: string): Promise<Session> {
    const response = await this.request<ApiResponse<Session>>(
      `/sessions/${sessionId}/audio/retry`,
      {
        method: 'POST',
      }
    )
    return response.data
  }

  // Notes
  async getNotes(sessionId: string): Promise<Note[]> {
    const response = await this.request<ApiResponse<Note[]>>(
      `/sessions/${sessionId}/notes`
    )
    return response.data
  }

  async updateNote(
    sessionId: string,
    noteId: string,
    content: string
  ): Promise<Note> {
    const response = await this.request<ApiResponse<Note>>(
      `/sessions/${sessionId}/notes/${noteId}`,
      {
        method: 'PATCH',
        body: JSON.stringify({ content }),
      }
    )
    return response.data
  }

  async approveNote(
    sessionId: string,
    noteId: string,
    comment?: string
  ): Promise<Note> {
    const response = await this.request<ApiResponse<Note>>(
      `/sessions/${sessionId}/notes/${noteId}/approve`,
      {
        method: 'POST',
        body: JSON.stringify({ comment }),
      }
    )
    return response.data
  }

  async approveAllNotes(
    sessionId: string
  ): Promise<{ approved_count: number; skipped_count: number }> {
    const response = await this.request<
      ApiResponse<{ approved_count: number; skipped_count: number }>
    >(`/sessions/${sessionId}/notes/approve-all`, {
      method: 'POST',
    })
    return response.data
  }

  async generateNotes(sessionId: string, force?: boolean): Promise<void> {
    await this.request(`/sessions/${sessionId}/notes/generate`, {
      method: 'POST',
      body: JSON.stringify({ force: force || false }),
    })
  }

  // Patients
  async getPatients(
    params?: PatientListParams
  ): Promise<{ data: Patient[]; total: number }> {
    const queryParams = new URLSearchParams()
    if (params?.page) queryParams.set('page', String(params.page))
    if (params?.limit) queryParams.set('limit', String(params.limit))
    if (params?.search) queryParams.set('search', params.search)

    const query = queryParams.toString()
    const response = await this.request<ApiResponse<Patient[]>>(
      `/patients${query ? '?' + query : ''}`
    )
    return {
      data: response.data,
      total: response.meta?.total || 0,
    }
  }

  async createPatient(data: PatientCreate): Promise<Patient> {
    const response = await this.request<ApiResponse<Patient>>('/patients', {
      method: 'POST',
      body: JSON.stringify(data),
    })
    return response.data
  }

  async getPatient(patientId: string): Promise<Patient> {
    const response = await this.request<ApiResponse<Patient>>(
      `/patients/${patientId}`
    )
    return response.data
  }

  async updatePatient(
    patientId: string,
    data: Partial<PatientCreate>
  ): Promise<Patient> {
    const response = await this.request<ApiResponse<Patient>>(
      `/patients/${patientId}`,
      {
        method: 'PATCH',
        body: JSON.stringify(data),
      }
    )
    return response.data
  }

  // Delivery
  async sendSession(sessionId: string, data?: SendRequest): Promise<void> {
    await this.request(`/sessions/${sessionId}/send`, {
      method: 'POST',
      body: JSON.stringify(data || {}),
    })
  }

  async getDeliveries(sessionId: string): Promise<Delivery[]> {
    const response = await this.request<ApiResponse<Delivery[]>>(
      `/sessions/${sessionId}/deliveries`
    )
    return response.data
  }

  // Settings
  async getSettings(): Promise<PracticeSettings> {
    const response = await this.request<ApiResponse<PracticeSettings>>(
      '/settings'
    )
    return response.data
  }

  async updateSettings(
    data: Partial<PracticeSettings>
  ): Promise<PracticeSettings> {
    const response = await this.request<ApiResponse<PracticeSettings>>(
      '/settings',
      {
        method: 'PATCH',
        body: JSON.stringify(data),
      }
    )
    return response.data
  }
}

export const api = new WellQApi()
