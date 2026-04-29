import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'
import { NoteType, SessionState } from '@/types'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDate(date: string | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}

export function formatDateTime(date: string | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function formatDuration(seconds: number): string {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

export function noteTypeLabel(type: NoteType): string {
  const labels: Record<NoteType, string> = {
    soap_notes: 'SOAP Session Notes',
    patient_summary_letter: 'Patient Summary Letter',
    referral_letter: 'Referral Letter',
    thankyou_letter: 'Thank You Letter',
    appointment_note_2: 'Appointment Note',
  }
  return labels[type] || type
}

export function noteTypeIcon(type: NoteType): string {
  const icons: Record<NoteType, string> = {
    soap_notes: '📋',
    patient_summary_letter: '📄',
    referral_letter: '✉️',
    thankyou_letter: '💌',
    appointment_note_2: '🗓️',
  }
  return icons[type] || '📄'
}

export function sessionStateColor(
  state: SessionState
): 'slate' | 'blue' | 'orange' | 'green' | 'red' {
  switch (state) {
    case 'created':
      return 'slate'
    case 'recording':
    case 'uploaded':
    case 'transcribing':
    case 'generating':
      return 'blue'
    case 'review':
      return 'orange'
    case 'sending':
      return 'blue'
    case 'completed':
      return 'green'
    case 'cancelled':
    case 'failed':
      return 'red'
    default:
      return 'slate'
  }
}

export function sessionStateLabel(state: SessionState): string {
  const labels: Record<SessionState, string> = {
    created: 'Created',
    recording: 'Recording',
    uploaded: 'Uploaded',
    transcribing: 'Transcribing',
    generating: 'Generating Notes',
    review: 'Review',
    sending: 'Sending',
    completed: 'Completed',
    cancelled: 'Cancelled',
    failed: 'Failed',
  }
  return labels[state] || state
}

export function deliveryStatusBadgeColor(
  status: string
): 'slate' | 'blue' | 'orange' | 'green' | 'red' {
  switch (status) {
    case 'queued':
      return 'blue'
    case 'sent':
    case 'delivered':
      return 'green'
    case 'bounced':
      return 'orange'
    case 'failed':
      return 'red'
    default:
      return 'slate'
  }
}
