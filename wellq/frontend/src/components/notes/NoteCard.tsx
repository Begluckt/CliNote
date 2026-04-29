'use client'

import { useState } from 'react'
import { Note } from '@/types'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { noteTypeLabel, noteTypeIcon } from '@/lib/utils'
import { Check, Edit2, Loader } from 'lucide-react'
import { cn } from '@/lib/utils'

interface NoteCardProps {
  note: Note
  onApprove: (noteId: string) => Promise<void>
  onEdit: (noteId: string, content: string) => Promise<void>
}

export function NoteCard({ note, onApprove, onEdit }: NoteCardProps) {
  const [isEditing, setIsEditing] = useState(false)
  const [editContent, setEditContent] = useState(note.content)
  const [isApproving, setIsApproving] = useState(false)
  const [isSaving, setIsSaving] = useState(false)

  const handleApprove = async () => {
    setIsApproving(true)
    try {
      await onApprove(note.note_id)
    } finally {
      setIsApproving(false)
    }
  }

  const handleSaveEdit = async () => {
    setIsSaving(true)
    try {
      await onEdit(note.note_id, editContent)
      setIsEditing(false)
    } finally {
      setIsSaving(false)
    }
  }

  const isGenerating = note.state === 'generating'
  const isApproved = note.state === 'approved'
  const isFailed = note.state === 'failed'

  return (
    <Card
      className={cn(
        'relative overflow-hidden transition-all',
        isGenerating && 'opacity-75 border-blue-200',
        isFailed && 'border-danger'
      )}
    >
      {isGenerating && (
        <div className="absolute inset-0 bg-gradient-to-r from-blue-50 to-transparent opacity-50 pointer-events-none" />
      )}

      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-2">
            <span className="text-2xl">{noteTypeIcon(note.type)}</span>
            <div>
              <CardTitle className="text-base">
                {noteTypeLabel(note.type)}
              </CardTitle>
              {note.version > 1 && (
                <p className="text-xs text-gray-500 dark:text-gray-400">
                  v{note.version}
                </p>
              )}
            </div>
          </div>

          {isGenerating && (
            <Badge variant="secondary" className="flex items-center gap-1">
              <Loader className="h-3 w-3 animate-spin" />
              Generating
            </Badge>
          )}
          {isApproved && (
            <Badge variant="success" className="flex items-center gap-1">
              <Check className="h-3 w-3" />
              Approved
            </Badge>
          )}
          {isFailed && (
            <Badge variant="destructive">Failed</Badge>
          )}
          {!isGenerating && !isApproved && !isFailed && (
            <Badge variant="default">Ready</Badge>
          )}
        </div>
      </CardHeader>

      <CardContent>
        {isEditing ? (
          <div className="space-y-4">
            <textarea
              value={editContent}
              onChange={(e) => setEditContent(e.target.value)}
              className="w-full h-48 p-3 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white text-sm font-mono resize-none"
            />
            <div className="flex gap-2 justify-end">
              <Button
                variant="outline"
                size="sm"
                onClick={() => {
                  setIsEditing(false)
                  setEditContent(note.content)
                }}
              >
                Cancel
              </Button>
              <Button
                size="sm"
                onClick={handleSaveEdit}
                disabled={isSaving}
              >
                {isSaving ? 'Saving...' : 'Save'}
              </Button>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="max-h-48 overflow-y-auto p-3 bg-surface-secondary dark:bg-gray-900 rounded-button text-sm text-gray-700 dark:text-gray-300 whitespace-pre-wrap font-mono">
              {note.content}
            </div>

            {!isGenerating && !isApproved && !isFailed && (
              <div className="flex gap-2 justify-end">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setIsEditing(true)}
                >
                  <Edit2 className="h-4 w-4 mr-1" />
                  Edit
                </Button>
                <Button
                  size="sm"
                  onClick={handleApprove}
                  disabled={isApproving}
                  variant="success"
                >
                  {isApproving ? (
                    <>
                      <Loader className="h-4 w-4 animate-spin mr-1" />
                      Approving...
                    </>
                  ) : (
                    <>
                      <Check className="h-4 w-4 mr-1" />
                      Approve
                    </>
                  )}
                </Button>
              </div>
            )}
          </div>
        )}
      </CardContent>
    </Card>
  )
}
