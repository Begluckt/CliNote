export type SessionState = 'created' | 'recording' | 'uploaded' | 'transcribing' | 'generating' | 'review' | 'sending' | 'completed' | 'cancelled' | 'failed'
export type NoteType = 'soap_notes' | 'patient_summary_letter' | 'referral_letter' | 'thankyou_letter' | 'appointment_note_2'
export type NoteState = 'generating' | 'ready' | 'approved' | 'failed' | 'sent'
export type DeliveryStatus = 'queued' | 'sent' | 'delivered' | 'bounced' | 'failed'

export interface SessionFlags {
  is_urgent: boolean
  requires_review: boolean
  follow_up_needed: boolean
}

export interface Patient {
  patient_id: string
  full_name: string
  dob: string
  nhs_number?: string
  email?: string
  phone?: string
  assigned_to?: string
  session_count: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface Session {
  session_id: string
  patient_id: string
  state: SessionState
  session_type: string
  flags: SessionFlags
  created_by: string
  audio_duration_s?: number
  transcript_id?: string
  notes_count: number
  approved_count: number
  created_at: string
  updated_at: string
}

export interface NoteHistory {
  version: number
  content: string
  edited_at: string
  edited_by: string
}

export interface Note {
  note_id: string
  session_id: string
  type: NoteType
  state: NoteState
  content: string
  version: number
  history: NoteHistory[]
  approved_by?: string
  approved_at?: string
  created_at: string
  updated_at: string
}

export interface Delivery {
  delivery_id: string
  note_id: string
  note_type: NoteType
  recipient: string
  recipient_name: string
  status: DeliveryStatus
  sent_at?: string
  error?: string
  created_at: string
}

export interface PracticeSettings {
  practice_name: string
  practice_address: string
  practice_phone: string
  practice_email: string
  smtp_host: string
  smtp_port: number
  smtp_user: string
  smtp_password: string
  default_routing: Record<string, string[]>
}

export interface ApiResponse<T> {
  success: boolean
  data: T
  meta?: {
    total: number
    page: number
    limit: number
  }
}

export interface ApiError {
  success: false
  error: {
    code: string
    message: string
  }
}

export interface SessionCreate {
  patient_id: string
  session_type: string
  referred_by?: string
  flags: SessionFlags
}

export interface SessionListParams {
  page?: number
  limit?: number
  state?: SessionState
  patient_id?: string
}

export interface PatientCreate {
  full_name: string
  dob: string
  nhs_number?: string
  email?: string
  phone?: string
  assigned_to?: string
}

export interface PatientListParams {
  page?: number
  limit?: number
  search?: string
}

export interface SendRequest {
  recipients?: Record<string, string[]>
}

export interface AudioUploadResponse {
  session_id: string
  audio_duration_s: number
  transcript_id: string
  state: SessionState
}
