'use client'

import { useState, useEffect } from 'react'
import { api } from '@/lib/api'
import { PracticeSettings } from '@/types'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useToast } from '@/hooks/useToast'
import { Loader } from 'lucide-react'

export default function SettingsPage() {
  const { toast } = useToast()

  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [settings, setSettings] = useState<Partial<PracticeSettings>>({})

  useEffect(() => {
    const loadSettings = async () => {
      try {
        const data = await api.getSettings()
        setSettings(data)
      } catch (err) {
        toast({
          title: 'Error',
          description:
            err instanceof Error ? err.message : 'Failed to load settings',
          variant: 'destructive',
        })
      } finally {
        setLoading(false)
      }
    }

    loadSettings()
  }, [toast])

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setSubmitting(true)

    try {
      await api.updateSettings(settings)
      toast({
        title: 'Success',
        description: 'Settings updated successfully',
        variant: 'success',
      })
    } catch (err) {
      toast({
        title: 'Error',
        description:
          err instanceof Error ? err.message : 'Failed to update settings',
        variant: 'destructive',
      })
    } finally {
      setSubmitting(false)
    }
  }

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-12 text-center">
        <Loader className="h-8 w-8 animate-spin mx-auto text-primary" />
        <p className="text-gray-600 dark:text-gray-400 mt-4">
          Loading settings...
        </p>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-navy dark:text-white">
          Settings
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-2">
          Configure practice information and delivery settings
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Practice Information */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Practice Information</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                Practice Name
              </label>
              <input
                type="text"
                value={settings.practice_name || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    practice_name: e.target.value,
                  })
                }
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                Address
              </label>
              <textarea
                value={settings.practice_address || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    practice_address: e.target.value,
                  })
                }
                rows={3}
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                Phone
              </label>
              <input
                type="tel"
                value={settings.practice_phone || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    practice_phone: e.target.value,
                  })
                }
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                Email
              </label>
              <input
                type="email"
                value={settings.practice_email || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    practice_email: e.target.value,
                  })
                }
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>
          </CardContent>
        </Card>

        {/* SMTP Settings */}
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Email (SMTP) Settings</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                SMTP Host
              </label>
              <input
                type="text"
                value={settings.smtp_host || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    smtp_host: e.target.value,
                  })
                }
                placeholder="smtp.example.com"
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                SMTP Port
              </label>
              <input
                type="number"
                value={settings.smtp_port || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    smtp_port: parseInt(e.target.value) || 0,
                  })
                }
                placeholder="587"
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                SMTP Username
              </label>
              <input
                type="text"
                value={settings.smtp_user || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    smtp_user: e.target.value,
                  })
                }
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-navy dark:text-white mb-2">
                SMTP Password
              </label>
              <input
                type="password"
                value={settings.smtp_password || ''}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    smtp_password: e.target.value,
                  })
                }
                className="w-full px-4 py-2 border border-border rounded-button bg-white dark:bg-gray-900 text-navy dark:text-white"
              />
            </div>
          </CardContent>
        </Card>

        {/* Submit */}
        <div className="flex gap-3 justify-end">
          <Button variant="outline" disabled={submitting}>
            Reset
          </Button>
          <Button type="submit" disabled={submitting}>
            {submitting && <Loader className="h-4 w-4 animate-spin mr-2" />}
            Save Settings
          </Button>
        </div>
      </form>
    </div>
  )
}
