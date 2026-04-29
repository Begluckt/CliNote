'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/useToast'
import { Loader } from 'lucide-react'

export default function NewPatientPage() {
  const router = useRouter()
  const { toast } = useToast()

  const [submitting, setSubmitting] = useState(false)
  const [formData, setFormData] = useState({
    full_name: '',
    dob: '',
    nhs_number: '',
    email: '',
    phone: '',
    assigned_to: '',
  })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!formData.full_name || !formData.dob) {
      toast({
        title: 'Error',
        description: 'Please fill in all required fields',
        variant: 'destructive',
      })
      return
    }

    setSubmitting(true)
    try {
      const patient = await api.createPatient({
        full_name: formData.full_name,
        dob: formData.dob,
        nhs_number: formData.nhs_number || undefined,
        email: formData.email || undefined,
        phone: formData.phone || undefined,
        assigned_to: formData.assigned_to || undefined,
      })

      toast({
        title: 'Success',
        description: 'Patient created successfully',
        variant: 'success',
      })

      router.push('/patients')
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to create patient',
        variant: 'destructive',
      })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Create New Patient
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Add a new patient to the system
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Full Name */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Full Name</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="text"
              value={formData.full_name}
              onChange={(e) =>
                setFormData({ ...formData, full_name: e.target.value })
              }
              placeholder="Enter patient full name"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              required
            />
          </CardContent>
        </Card>

        {/* Date of Birth */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Date of Birth</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="date"
              value={formData.dob}
              onChange={(e) =>
                setFormData({ ...formData, dob: e.target.value })
              }
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              required
            />
          </CardContent>
        </Card>

        {/* NHS Number */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">NHS Number (Optional)</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="text"
              value={formData.nhs_number}
              onChange={(e) =>
                setFormData({ ...formData, nhs_number: e.target.value })
              }
              placeholder="e.g., 123 456 7890"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            />
          </CardContent>
        </Card>

        {/* Email */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Email (Optional)</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="email"
              value={formData.email}
              onChange={(e) =>
                setFormData({ ...formData, email: e.target.value })
              }
              placeholder="patient@example.com"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            />
          </CardContent>
        </Card>

        {/* Phone */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Phone (Optional)</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="tel"
              value={formData.phone}
              onChange={(e) =>
                setFormData({ ...formData, phone: e.target.value })
              }
              placeholder="+44 123 456 7890"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            />
          </CardContent>
        </Card>

        {/* Assigned To */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Assigned To (Optional)</CardTitle>
          </CardHeader>
          <CardContent>
            <input
              type="text"
              value={formData.assigned_to}
              onChange={(e) =>
                setFormData({ ...formData, assigned_to: e.target.value })
              }
              placeholder="Doctor name"
              className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
            />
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
            Create Patient
          </Button>
        </div>
      </form>
    </div>
  )
}
