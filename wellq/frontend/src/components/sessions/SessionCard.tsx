'use client'

import Link from 'next/link'
import { Session, Patient } from '@/types'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { formatDate, sessionStateLabel, sessionStateColor } from '@/lib/utils'
import { ChevronRight } from 'lucide-react'
import { useState, useEffect } from 'react'
import { api } from '@/lib/api'

interface SessionCardProps {
  session: Session
}

const stateColors: Record<string, string> = {
  slate: 'bg-slate-100 text-slate-800',
  blue: 'bg-blue-100 text-blue-800',
  orange: 'bg-orange-100 text-orange-800',
  green: 'bg-green-100 text-green-800',
  red: 'bg-red-100 text-red-800',
}

export function SessionCard({ session }: SessionCardProps) {
  const [patient, setPatient] = useState<Patient | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadPatient = async () => {
      try {
        const p = await api.getPatient(session.patient_id)
        setPatient(p)
      } catch (err) {
        console.error('Failed to load patient:', err)
      } finally {
        setLoading(false)
      }
    }

    loadPatient()
  }, [session.patient_id])

  const getNextHref = () => {
    switch (session.state) {
      case 'created':
        return `/sessions/${session.session_id}/record`
      case 'recording':
      case 'uploaded':
      case 'transcribing':
      case 'generating':
        return `/sessions/${session.session_id}/processing`
      case 'review':
        return `/sessions/${session.session_id}/review`
      case 'sending':
        return `/sessions/${session.session_id}/send`
      case 'completed':
        return `/sessions/${session.session_id}/done`
      default:
        return `/sessions/${session.session_id}`
    }
  }

  const colorName = sessionStateColor(session.state)
  const colorClass = stateColors[colorName]
  const statusLabel = sessionStateLabel(session.state)

  return (
    <Link href={getNextHref()}>
      <Card className="hover:shadow-md hover:border-primary transition-all cursor-pointer">
        <CardContent className="flex items-center justify-between">
          <div className="flex-1">
            <div className="flex items-center gap-3 mb-2">
              <h3 className="text-lg font-semibold text-navy dark:text-white">
                {loading ? 'Loading...' : patient?.full_name || 'Unknown'}
              </h3>
              <Badge variant="secondary">{session.notes_count} notes</Badge>
            </div>
            <div className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400">
              <span>{formatDate(session.created_at)}</span>
              <span>•</span>
              <span>{session.session_type}</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className={`px-3 py-1 rounded-button text-sm font-medium ${colorClass}`}>
              {statusLabel}
            </div>
            <ChevronRight className="h-5 w-5 text-gray-400 dark:text-gray-500" />
          </div>
        </CardContent>
      </Card>
    </Link>
  )
}
