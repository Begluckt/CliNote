'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import { Patient, SessionCreate, SessionFlags } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/useToast'
import { Loader } from 'lucide-react'

export default function NewSessionPage() {
  const router = useRouter()
  const { toast } = useToast()

  const [patients, setPatients] = useState<Patient[]>([])
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)

  const [formData, setFormData] = useState({
    patient_id: '',
    session_type: 'consultation',
    referred_by: '',
    flags: {
      is_urgent: false,
      requires_review: false,
      follow_up_needed: false,
    } as SessionFlags,
  })

  useEffect(() => {
    const loadPatients = async () => {
      try {
        const result = await api.getPatients({ limit: 1000 })
        setPatients(result.data)
      } catch (err) {
        toast({
          title: 'Error',
          description:
            err instanceof Error
              ? err.message
              : 'Failed to load patients',
          variant: 'destructive',
        })
      } finally {
        setLoading(false)
      }
    }

    loadPatients()
  }, [toast])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!formData.patient_id) {
      toast({
        title: 'Error',
        description: 'Please select a patient',
        variant: 'destructive',
      })
      return
    }

    setSubmitting(true)
    try {
      const session = await api.createSession({
        patient_id: formData.patient_id,
        session_type: formData.session_type,
        referred_by: formData.referred_by || undefined,
        flags: formData.flags,
      })

      toast({
        title: 'Success',
        description: 'Session created successfully',
        variant: 'success',
      })

      router.push(`/sessions/${session.session_id}/record`)
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to create session',
        variant: 'destructive',
      })
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="max-w-2xl mx-auto py-12">
        <div className="space-y-4">
          {[...Array(3)].map((_, i) => (
            <Card key={i} className="h-16 animate-pulse" />
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Create New Session
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Set up a new clinical session for recording and note generation
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Patient Selection */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Select Patient</CardTitle>
          </CardHeader>
          <CardContent>
            <select
              value={formData.patient_id}
              onChange={(e) =>
                setFormData({ ...formData, patient_id: e.target.value })
              }
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            >
              <option value="">-- Choose a patient --</option>
              {patients.map((p) => (
                <option key={p.patient_id} value={p.patient_id}>
                  {p.full_name} {p.nhs_number ? `(NHS: ${p.nhs_number})` : ''}
                </option>
              ))}
            </select>
          </CardContent>
        </Card>

        {/* Session Type */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Session Type</CardTitle>
          </CardHeader>
          <CardContent>
            <select
              value={formData.session_type}
              onChange={(e) =>
                setFormData({ ...formData, session_type: e.target.value })
              }
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            >
              <option value="consultation">Consultation</option>
              <option value="follow_up">Follow-up</option>
              <option value="procedure">Procedure</option>
              <option value="check_up">Check-up</option>
            </select>
          </CardContent>
        </Card>

        {/* Referred By */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Referred By (Optional)</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="text"
              value={formData.referred_by}
              onChange={(e) =>
                setFormData({ ...formData, referred_by: e.target.value })
              }
              placeholder="GP name or reference"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            />
          </CardContent>
        </Card>

        {/* Clinical Flags */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Clinical Flags</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {[
              { key: 'is_urgent' as const, label: 'Urgent' },
              { key: 'requires_review' as const, label: 'Requires Review' },
              { key: 'follow_up_needed' as const, label: 'Follow-up Needed' },
            ].map(({ key, label }) => (
              <label key={key} className="flex items-center gap-3">
                <input
                  type="checkbox"
                  checked={formData.flags[key]}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      flags: {
                        ...formData.flags,
                        [key]: e.target.checked,
                      },
                    })
                  }
                  className="w-5 h-5 border-border rounded"
                />
                <span className="text-navy dark:text-white">{label}</span>
              </label>
            ))}
          </CardContent>
        </Card>

        {/* Submit */}
        <div className="flex gap-3 justify-end">
          <Button
            type="button"
            variant="outline"
            onClick={() => router.back()}
            disabled={submitting}
          >
            Cancel
          </Button>
          <Button type="submit" disabled={submitting}>
            {submitting && <Loader className="h-4 w-4 animate-spin mr-2" />}
            Start Recording
          </Button>
        </div>
      </form>
    </div>
  )
}
