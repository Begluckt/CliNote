'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { api } from '@/lib/api'
import { Session, SessionState } from '@/types'
import { SessionCard } from '@/components/sessions/SessionCard'
import { Button } from '@/components/ui/button'
import { Card } from '@/components/ui/card'
import { Plus } from 'lucide-react'

type Filter = 'all' | 'recording' | 'review' | 'completed'

export default function SessionsPage() {
  const [sessions, setSessions] = useState<Session[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [filter, setFilter] = useState<Filter>('all')

  useEffect(() => {
    const loadSessions = async () => {
      try {
        setLoading(true)
        setError(null)
        const result = await api.getSessions({
          limit: 100,
          state:
            filter === 'all'
              ? undefined
              : (filter === 'recording'
                  ? 'recording'
                  : filter === 'review'
                    ? 'review'
                    : 'completed') as SessionState,
        })
        setSessions(result.data)
      } catch (err) {
        const message =
          err instanceof Error ? err.message : 'Failed to load sessions'
        setError(message)
      } finally {
        setLoading(false)
      }
    }

    loadSessions()
  }, [filter])

  const filters: { label: string; value: Filter }[] = [
    { label: 'All', value: 'all' },
    { label: 'Recording', value: 'recording' },
    { label: 'Review', value: 'review' },
    { label: 'Completed', value: 'completed' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-navy dark:text-white">
            Sessions
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Manage your clinical session recordings and notes
          </p>
        </div>
        <Link href="/sessions/new">
          <Button>
            <Plus className="h-5 w-5 mr-2" />
            New Session
          </Button>
        </Link>
      </div>

      {/* Filter Tabs */}
      <div className="flex gap-2 border-b border-border pb-4">
        {filters.map((f) => (
          <button
            key={f.value}
            onClick={() => setFilter(f.value)}
            className={`px-4 py-2 text-sm font-medium rounded-button transition ${
              filter === f.value
                ? 'bg-primary text-white'
                : 'text-navy dark:text-gray-300 hover:bg-surface-secondary dark:hover:bg-gray-800'
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Loading State */}
      {loading && (
        <div className="space-y-3">
          {[...Array(3)].map((_, i) => (
            <Card key={i} className="animate-pulse h-24" />
          ))}
        </div>
      )}

      {/* Error State */}
      {error && (
        <Card className="border-danger bg-red-50 dark:bg-red-900/10 p-4">
          <p className="text-danger dark:text-red-400 text-sm">{error}</p>
        </Card>
      )}

      {/* Sessions List */}
      {!loading && !error && sessions.length === 0 && (
        <Card className="text-center py-12">
          <p className="text-gray-600 dark:text-gray-400">
            No sessions found. Create one to get started.
          </p>
          <Link href="/sessions/new" className="mt-4">
            <Button>Create First Session</Button>
          </Link>
        </Card>
      )}

      {!loading && !error && sessions.length > 0 && (
        <div className="space-y-3">
          {sessions.map((session) => (
            <SessionCard key={session.session_id} session={session} />
          ))}
        </div>
      )}
    </div>
  )
}
