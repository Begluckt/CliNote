'use client'

import { useRouter, useParams } from 'next/navigation'
import { useNotes } from '@/hooks/useNotes'
import { useSession } from '@/hooks/useSession'
import { api } from '@/lib/api'
import { NoteGrid } from '@/components/notes/NoteGrid'
import { Card } from '@/components/ui/card'
import { useToast } from '@/hooks/useToast'
import { Loader } from 'lucide-react'

export default function ReviewPage() {
  const params = useParams()
  const router = useRouter()
  const { toast } = useToast()

  const sessionId = params.id as string
  const { notes, loading: notesLoading } = useNotes(sessionId)
  const { session } = useSession(sessionId)

  const handleApprove = async (noteId: string) => {
    try {
      await api.approveNote(sessionId, noteId)
      toast({
        title: 'Success',
        description: 'Note approved',
        variant: 'success',
      })
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to approve note',
        variant: 'destructive',
      })
    }
  }

  const handleEdit = async (noteId: string, content: string) => {
    try {
      await api.updateNote(sessionId, noteId, content)
      toast({
        title: 'Success',
        description: 'Note updated',
        variant: 'success',
      })
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to update note',
        variant: 'destructive',
      })
    }
  }

  const handleApproveAll = async () => {
    try {
      await api.approveAllNotes(sessionId)
    } catch (err) {
      throw err
    }
  }

  const handleProceed = () => {
    router.push(`/sessions/${sessionId}/send`)
  }

  if (notesLoading) {
    return (
      <div className="max-w-5xl mx-auto py-12 text-center">
        <Loader className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="text-gray-600 dark:text-gray-400 mt-4">
          Loading notes...
        </p>
      </div>
    )
  }

  if (notes.length === 0) {
    return (
      <div className="max-w-5xl mx-auto py-12">
        <Card className="text-center py-12">
          <p className="text-gray-600 dark:text-gray-400">
            No notes available yet
          </p>
        </Card>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Review Notes
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Review and approve the generated clinical notes before sending
        </p>
      </div>

      {/* Notes Grid */}
      <NoteGrid
        notes={notes}
        onApprove={handleApprove}
        onEdit={handleEdit}
        onApproveAll={handleApproveAll}
        onProceed={handleProceed}
        isLoading={false}
      />
    </div>
  )
}
