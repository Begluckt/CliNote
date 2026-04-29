'use client'

import { useState, useEffect } from 'react'
import { useRouter, useParams } from 'next/navigation'
import { api } from '@/lib/api'
import { useSession } from '@/hooks/useSession'
import { Patient } from '@/types'
import { RecordButton } from '@/components/sessions/RecordButton'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/useToast'
import { Loader } from 'lucide-react'

export default function RecordPage() {
  const params = useParams()
  const router = useRouter()
  const { toast } = useToast()

  const sessionId = params.id as string
  const { session, loading: sessionLoading } = useSession(sessionId)

  const [patient, setPatient] = useState<Patient | null>(null)
  const [uploading, setUploading] = useState(false)

  useEffect(() => {
    if (!session?.patient_id) return

    const loadPatient = async () => {
      try {
        const p = await api.getPatient(session.patient_id)
        setPatient(p)
      } catch (err) {
        console.error('Failed to load patient:', err)
      }
    }

    loadPatient()
  }, [session?.patient_id])

  const handleAudioStop = async (blob: Blob, durationSeconds: number) => {
    setUploading(true)
    try {
      await api.uploadAudio(sessionId, new File([blob], 'recording.webm'))
      toast({
        title: 'Success',
        description: 'Audio uploaded successfully',
        variant: 'success',
      })
      router.push(`/sessions/${sessionId}/processing`)
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error
            ? err.message
            : 'Failed to upload audio',
        variant: 'destructive',
      })
      setUploading(false)
    }
  }

  if (sessionLoading) {
    return (
      <div className="max-w-2xl mx-auto py-12 text-center">
        <Loader className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="text-gray-600 dark:text-gray-400 mt-4">Loading session...</p>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Recording Session
        </h1>
        {patient && (
          <p className="text-gray-600 dark:text-gray-400 mt-2">
            Patient: <span className="font-semibold text-navy dark:text-white">{patient.full_name}</span>
          </p>
        )}
      </div>

      {/* Recording Card */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Start Recording</CardTitle>
        </CardHeader>
        <CardContent className="py-12">
          <RecordButton
            onStop={handleAudioStop}
            disabled={uploading}
          />
          {uploading && (
            <div className="text-center mt-4">
              <Loader className="h-5 w-5 animate-spin mx-auto text-primary" />
              <p className="text-gray-600 dark:text-gray-400 mt-2 text-sm">
                Uploading audio...
              </p>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Instructions */}
      <Card>
        <CardHeader>
          <CardTitle className="text-sm">Instructions</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2 text-sm text-gray-600 dark:text-gray-400">
          <p>1. Click the microphone button to start recording</p>
          <p>2. Speak clearly into your microphone</p>
          <p>3. Record the complete clinical session</p>
          <p>4. Click the stop button when finished</p>
          <p>5. The audio will be uploaded and processed</p>
        </CardContent>
      </Card>
    </div>
  )
}
