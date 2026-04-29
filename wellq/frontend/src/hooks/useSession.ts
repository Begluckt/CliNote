'use client'

import { useState, useEffect } from 'react'
import { Session } from '@/types'
import { subscribeToSession } from '@/lib/firebase'

interface UseSessionReturn {
  session: Partial<Session> | null
  loading: boolean
  error: string | null
}

export function useSession(sessionId: string | null): UseSessionReturn {
  const [session, setSession] = useState<Partial<Session> | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!sessionId) {
      setSession(null)
      setLoading(false)
      return
    }

    try {
      setLoading(true)
      setError(null)

      const unsubscribe = subscribeToSession(sessionId, (updatedSession) => {
        setSession(updatedSession)
        setLoading(false)
      })

      return () => {
        unsubscribe()
      }
    } catch (err) {
      const message =
        err instanceof Error ? err.message : 'Failed to load session'
      setError(message)
      setLoading(false)
    }
  }, [sessionId])

  return { session, loading, error }
}
