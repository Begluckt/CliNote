'use client'

import { Note } from '@/types'
import { NoteCard } from './NoteCard'
import { Button } from '@/components/ui/button'
import { useToast } from '@/hooks/useToast'

interface NoteGridProps {
  notes: Note[]
  onApprove: (noteId: string) => Promise<void>
  onEdit: (noteId: string, content: string) => Promise<void>
  onApproveAll?: () => Promise<void>
  onProceed?: () => void
  isLoading?: boolean
}

export function NoteGrid({
  notes,
  onApprove,
  onEdit,
  onApproveAll,
  onProceed,
  isLoading = false,
}: NoteGridProps) {
  const { toast } = useToast()
  const approvedCount = notes.filter((n) => n.state === 'approved').length
  const totalCount = notes.filter((n) => n.state !== 'generating').length

  const handleApproveAll = async () => {
    if (!onApproveAll) return
    try {
      await onApproveAll()
      toast({
        title: 'Success',
        description: 'All notes approved',
        variant: 'success',
      })
    } catch (err) {
      const message =
        err instanceof Error ? err.message : 'Failed to approve notes'
      toast({
        title: 'Error',
        description: message,
        variant: 'destructive',
      })
    }
  }

  if (notes.length === 0) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-600 dark:text-gray-400">
          No notes generated yet
        </p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Progress Bar */}
      {totalCount > 0 && (
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-sm font-medium text-navy dark:text-white">
              Approval Progress
            </span>
            <span className="text-sm text-gray-600 dark:text-gray-400">
              {approvedCount} of {totalCount}
            </span>
          </div>
          <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
            <div
              className="bg-primary h-2 rounded-full transition-all duration-300"
              style={{
                width: `${totalCount > 0 ? (approvedCount / totalCount) * 100 : 0}%`,
              }}
            />
          </div>
        </div>
      )}

      {/* Notes Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {notes.map((note) => (
          <NoteCard
            key={note.note_id}
            note={note}
            onApprove={onApprove}
            onEdit={onEdit}
          />
        ))}
      </div>

      {/* Actions */}
      <div className="flex gap-3 justify-end pt-4 border-t border-border">
        {onApproveAll && approvedCount < totalCount && (
          <Button
            variant="outline"
            onClick={handleApproveAll}
            disabled={isLoading}
          >
            Approve All
          </Button>
        )}
        {onProceed && (
          <Button
            onClick={onProceed}
            disabled={approvedCount === 0 || isLoading}
          >
            Proceed to Send
          </Button>
        )}
      </div>
    </div>
  )
}
