'use client'

import { useEffect, useState } from 'react'
import Link from 'next/link'
import { useParams } from 'next/navigation'
import { api } from '@/lib/api'
import { Delivery } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { CheckCircle, Loader } from 'lucide-react'
import { deliveryStatusBadgeColor, formatDateTime } from '@/lib/utils'

const statusColors: Record<string, string> = {
  slate: 'bg-slate-100 text-slate-800',
  blue: 'bg-blue-100 text-blue-800',
  orange: 'bg-orange-100 text-orange-800',
  green: 'bg-green-100 text-green-800',
  red: 'bg-red-100 text-red-800',
}

export default function DonePage() {
  const params = useParams()
  const sessionId = params.id as string

  const [deliveries, setDeliveries] = useState<Delivery[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadDeliveries = async () => {
      try {
        const data = await api.getDeliveries(sessionId)
        setDeliveries(data)
      } catch (err) {
        console.error('Failed to load deliveries:', err)
      } finally {
        setLoading(false)
      }
    }

    loadDeliveries()
  }, [sessionId])

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Success Animation */}
      <div className="text-center py-8">
        <div className="inline-flex items-center justify-center w-20 h-20 bg-green-100 dark:bg-green-900/30 rounded-full mb-4">
          <CheckCircle className="h-10 w-10 text-success animate-bounce" />
        </div>
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Session Complete
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Your clinical notes have been successfully generated and sent
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
              Session ID
            </p>
            <p className="font-mono text-sm text-navy dark:text-white break-all">
              {sessionId}
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="pt-6">
            <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">
              Status
            </p>
            <Badge variant="success" className="text-base">
              Completed
            </Badge>
          </CardContent>
        </Card>
      </div>

      {/* Delivery Log */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Delivery Log</CardTitle>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="text-center py-8">
              <Loader className="h-6 w-6 animate-spin mx-auto text-primary" />
              <p className="text-gray-600 dark:text-gray-400 mt-2 text-sm">
                Loading delivery status...
              </p>
            </div>
          ) : deliveries.length === 0 ? (
            <p className="text-gray-600 dark:text-gray-400 text-sm">
              No delivery records found
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border">
                    <th className="text-left py-3 px-2 font-semibold text-navy dark:text-white">
                      Document
                    </th>
                    <th className="text-left py-3 px-2 font-semibold text-navy dark:text-white">
                      Recipient
                    </th>
                    <th className="text-left py-3 px-2 font-semibold text-navy dark:text-white">
                      Status
                    </th>
                    <th className="text-left py-3 px-2 font-semibold text-navy dark:text-white">
                      Sent At
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {deliveries.map((delivery) => {
                    const colorName = deliveryStatusBadgeColor(
                      delivery.status
                    )
                    const colorClass = statusColors[colorName]

                    return (
                      <tr key={delivery.delivery_id} className="border-b border-border hover:bg-surface-secondary dark:hover:bg-gray-900 transition">
                        <td className="py-3 px-2 text-navy dark:text-white">
                          {delivery.note_type.replace(/_/g, ' ')}
                        </td>
                        <td className="py-3 px-2 text-gray-600 dark:text-gray-400">
                          <div>
                            <p className="font-medium text-navy dark:text-white">
                              {delivery.recipient_name}
                            </p>
                            <p className="text-xs">{delivery.recipient}</p>
                          </div>
                        </td>
                        <td className="py-3 px-2">
                          <div className={`inline-block px-2 py-1 rounded text-xs font-medium ${colorClass}`}>
                            {delivery.status.charAt(0).toUpperCase() +
                              delivery.status.slice(1)}
                          </div>
                        </td>
                        <td className="py-3 px-2 text-gray-600 dark:text-gray-400 text-xs">
                          {delivery.sent_at
                            ? formatDateTime(delivery.sent_at)
                            : 'Pending'}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Actions */}
      <div className="flex gap-3 justify-center sm:justify-end">
        <Link href="/sessions">
          <Button variant="outline">Back to Sessions</Button>
        </Link>
        <Link href="/sessions/new">
          <Button>New Session</Button>
        </Link>
      </div>
    </div>
  )
}
