'use client'

import { useState, useEffect } from 'react'
import { Note } from '@/types'
import { subscribeToNotes } from '@/lib/firebase'

interface UseNotesReturn {
  notes: Note[]
  loading: boolean
  error: string | null
}

export function useNotes(sessionId: string | null): UseNotesReturn {
  const [notes, setNotes] = useState<Note[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!sessionId) {
      setNotes([])
      setLoading(false)
      return
    }

    try {
      setLoading(true)
      setError(null)

      const unsubscribe = subscribeToNotes(sessionId, (updatedNotes) => {
        setNotes(updatedNotes)
        setLoading(false)
      })

      return () => {
        unsubscribe()
      }
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load notes'
      setError(message)
      setLoading(false)
    }
  }, [sessionId])

  return { notes, loading, error }
}
