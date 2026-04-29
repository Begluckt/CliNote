'use client'

import { useState, useEffect } from 'react'
import Link from 'next/link'
import { api } from '@/lib/api'
import { Patient } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { useToast } from '@/hooks/useToast'
import { Plus, Search, Loader } from 'lucide-react'
import { formatDate } from '@/lib/utils'

export default function PatientsPage() {
  const { toast } = useToast()

  const [patients, setPatients] = useState<Patient[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    const loadPatients = async () => {
      try {
        setLoading(true)
        setError(null)
        const result = await api.getPatients({
          limit: 1000,
          search: searchTerm || undefined,
        })
        setPatients(result.data)
      } catch (err) {
        const message =
          err instanceof Error ? err.message : 'Failed to load patients'
        setError(message)
        toast({
          title: 'Error',
          description: message,
          variant: 'destructive',
        })
      } finally {
        setLoading(false)
      }
    }

    const debounceTimer = setTimeout(loadPatients, 300)
    return () => clearTimeout(debounceTimer)
  }, [searchTerm, toast])

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-navy dark:text-white">
            Patients
          </h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Manage your patient records
          </p>
        </div>
        <Link href="/patients/new">
          <Button>
            <Plus className="h-5 w-5 mr-2" />
            New Patient
          </Button>
        </Link>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-3 h-5 w-5 text-gray-400" />
        <input
          type="text"
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          placeholder="Search patients by name or NHS number..."
          className="w-full pl-10 pr-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
        />
      </div>

      {/* Loading State */}
      {loading && (
        <div className="space-y-3">
          {[...Array(3)].map((_, i) => (
            <Card key={i} className="animate-pulse h-20" />
          ))}
        </div>
      )}

      {/* Error State */}
      {error && (
        <Card className="border-danger bg-red-50 dark:bg-red-900/10 p-4">
          <p className="text-danger dark:text-red-400 text-sm">{error}</p>
        </Card>
      )}

      {/* Empty State */}
      {!loading && !error && patients.length === 0 && (
        <Card className="text-center py-12">
          <p className="text-gray-600 dark:text-gray-400 mb-4">
            No patients found
          </p>
          <Link href="/patients/new">
            <Button>Add First Patient</Button>
          </Link>
        </Card>
      )}

      {/* Patients Grid */}
      {!loading && !error && patients.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {patients.map((patient) => (
            <Link
              key={patient.patient_id}
              href={`/patients/${patient.patient_id}`}
            >
              <Card className="hover:shadow-md hover:border-primary transition-all cursor-pointer h-full">
                <CardContent className="pt-6">
                  <div className="space-y-3">
                    <div className="flex items-start justify-between">
                      <div>
                        <h3 className="text-lg font-semibold text-navy dark:text-white">
                          {patient.full_name}
                        </h3>
                        {patient.nhs_number && (
                          <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                            NHS: {patient.nhs_number}
                          </p>
                        )}
                      </div>
                      {patient.is_active ? (
                        <Badge variant="success">Active</Badge>
                      ) : (
                        <Badge variant="secondary">Inactive</Badge>
                      )}
                    </div>

                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div>
                        <p className="text-gray-600 dark:text-gray-400 text-xs">
                          DOB
                        </p>
                        <p className="font-medium text-navy dark:text-white">
                          {formatDate(patient.dob)}
                        </p>
                      </div>
                      <div>
                        <p className="text-gray-600 dark:text-gray-400 text-xs">
                          Sessions
                        </p>
                        <p className="font-medium text-navy dark:text-white">
                          {patient.session_count}
                        </p>
                      </div>
                    </div>

                    {patient.email && (
                      <div>
                        <p className="text-gray-600 dark:text-gray-400 text-xs">
                          Email
                        </p>
                        <p className="text-sm text-navy dark:text-white break-all">
                          {patient.email}
                        </p>
                      </div>
                    )}

                    {patient.phone && (
                      <div>
                        <p className="text-gray-600 dark:text-gray-400 text-xs">
                          Phone
                        </p>
                        <p className="text-sm text-navy dark:text-white">
                          {patient.phone}
                        </p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
