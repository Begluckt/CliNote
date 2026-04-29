'use client'

import { useEffect, useState } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { useSession } from '@/hooks/useSession'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { CheckCircle, Circle, Loader } from 'lucide-react'
import { sessionStateLabel } from '@/lib/utils'

const pipelineSteps = [
  { state: 'uploaded', label: 'Audio Uploaded' },
  { state: 'transcribing', label: 'Transcribing' },
  { state: 'generating', label: 'Generating Notes' },
]

export default function ProcessingPage() {
  const params = useParams()
  const router = useRouter()

  const sessionId = params.id as string
  const { session, loading } = useSession(sessionId)
  const [transcript, setTranscript] = useState('')

  // Auto-redirect to review when ready
  useEffect(() => {
    if (session?.state === 'review') {
      const timer = setTimeout(() => {
        router.push(`/sessions/${sessionId}/review`)
      }, 2000)
      return () => clearTimeout(timer)
    }
  }, [session?.state, sessionId, router])

  const getStepStatus = (stepState: string) => {
    if (!session?.state) return 'pending'
    const stateOrder = ['uploaded', 'transcribing', 'generating', 'review']
    const sessionStateIndex = stateOrder.indexOf(session.state)
    const stepStateIndex = stateOrder.indexOf(stepState)

    if (stepStateIndex < sessionStateIndex) return 'completed'
    if (stepStateIndex === sessionStateIndex) return 'active'
    return 'pending'
  }

  if (loading) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <Loader className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="text-gray-600 dark:text-gray-400 mt-4">Loading...</p>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Processing Session
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Your clinical session is being processed
        </p>
      </div>

      {/* Status Badge */}
      {session && (
        <Card>
          <CardContent className="pt-6">
            <Badge variant="secondary" className="text-base px-4 py-2">
              {sessionStateLabel(session.state)}
            </Badge>
          </CardContent>
        </Card>
      )}

      {/* Pipeline Steps */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Processing Pipeline</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {pipelineSteps.map((step, index) => {
            const status = getStepStatus(step.state)
            const isActive = status === 'active'
            const isCompleted = status === 'completed'

            return (
              <div key={step.state}>
                <div className="flex items-center gap-3">
                  {isCompleted ? (
                    <CheckCircle className="h-6 w-6 text-success" />
                  ) : isActive ? (
                    <Loader className="h-6 w-6 text-primary animate-spin" />
                  ) : (
                    <Circle className="h-6 w-6 text-gray-400 dark:text-gray-600" />
                  )}
                  <span
                    className={`font-medium ${
                      isActive || isCompleted
                        ? 'text-navy dark:text-white'
                        : 'text-gray-500 dark:text-gray-400'
                    }`}
                  >
                    {step.label}
                  </span>
                </div>

                {index < pipelineSteps.length - 1 && (
                  <div className="ml-3 mt-2 mb-2 h-6 border-l-2 border-gray-300 dark:border-gray-600" />
                )}
              </div>
            )
          })}
        </CardContent>
      </Card>

      {/* Transcript Preview */}
      {session?.transcript_id && (
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Transcript Preview</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="bg-surface-secondary dark:bg-gray-900 p-4 rounded-button text-sm text-gray-700 dark:text-gray-300">
              <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">
                Transcript ID: {session.transcript_id}
              </p>
              {transcript || (
                <p className="italic text-gray-400 dark:text-gray-500">
                  Transcript will appear here as processing completes...
                </p>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Ready for Review */}
      {session?.state === 'review' && (
        <Card className="border-success bg-green-50 dark:bg-green-900/10">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-success">Ready for Review</h3>
                <p className="text-sm text-green-700 dark:text-green-400 mt-1">
                  Your notes have been generated and are ready for review
                </p>
              </div>
              <Button
                onClick={() => router.push(`/sessions/${sessionId}/review`)}
              >
                Review Notes
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Error State */}
      {session?.state === 'failed' && (
        <Card className="border-danger bg-red-50 dark:bg-red-900/10">
          <CardContent className="pt-6">
            <p className="text-danger dark:text-red-400 text-sm">
              Processing failed. Please try again or contact support.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
