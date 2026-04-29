'use client'

import { useState } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { useSession } from '@/hooks/useSession'
import { api } from '@/lib/api'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/hooks/useToast'
import { Loader, CheckCircle } from 'lucide-react'

export default function SendPage() {
  const params = useParams()
  const router = useRouter()
  const { toast } = useToast()

  const sessionId = params.id as string
  const { session, loading } = useSession(sessionId)
  const [sending, setSending] = useState(false)

  const handleConfirmSend = async () => {
    setSending(true)
    try {
      await api.sendSession(sessionId)
      toast({
        title: 'Success',
        description: 'Session sent for delivery',
        variant: 'success',
      })
      router.push(`/sessions/${sessionId}/done`)
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to send session',
        variant: 'destructive',
      })
      setSending(false)
    }
  }

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-12 text-center">
        <Loader className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="text-gray-600 dark:text-gray-400 mt-4">Loading...</p>
      </div>
    )
  }

  const approvedCount = session?.approved_count || 0
  const totalNotes = session?.notes_count || 0

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Confirm & Send
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Review the summary before sending your clinical notes
        </p>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <div className="text-3xl font-bold text-primary">
                {approvedCount}
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
                Documents Approved
              </p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <div className="text-3xl font-bold text-navy dark:text-white">
                {totalNotes}
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
                Total Notes
              </p>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <div className="text-center">
              <div className="text-3xl font-bold text-success">
                {Math.round((approvedCount / totalNotes) * 100)}%
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
                Complete
              </p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Delivery Information */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Delivery Information</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <h4 className="font-semibold text-navy dark:text-white">
              Recipients
            </h4>
            <div className="space-y-2">
              <div className="flex items-center justify-between p-3 bg-surface-secondary dark:bg-gray-900 rounded-button">
                <span className="text-sm">GP/Referrer</span>
                <Badge variant="success">Ready</Badge>
              </div>
              <div className="flex items-center justify-between p-3 bg-surface-secondary dark:bg-gray-900 rounded-button">
                <span className="text-sm">Patient Summary</span>
                <Badge variant="success">Ready</Badge>
              </div>
            </div>
          </div>

          <div className="border-t border-border pt-4">
            <p className="text-xs text-gray-600 dark:text-gray-400">
              The approved documents will be sent to the configured recipients
              via email or integrated EMR systems.
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Confirmation */}
      <Card className="border-success bg-green-50 dark:bg-green-900/10">
        <CardContent className="pt-6">
          <div className="flex items-start gap-3">
            <CheckCircle className="h-5 w-5 text-success mt-0.5 flex-shrink-0" />
            <div>
              <p className="font-semibold text-success mb-1">Ready to Send</p>
              <p className="text-sm text-green-700 dark:text-green-400">
                All approved notes are ready for delivery. Click confirm to
                proceed with sending.
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Actions */}
      <div className="flex gap-3 justify-end">
        <Button
          variant="outline"
          onClick={() => router.back()}
          disabled={sending}
        >
          Back to Review
        </Button>
        <Button
          onClick={handleConfirmSend}
          disabled={approvedCount === 0 || sending}
        >
          {sending && <Loader className="h-4 w-4 animate-spin mr-2" />}
          Confirm & Send
        </Button>
      </div>
    </div>
  )
}
