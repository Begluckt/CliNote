'use client'

import { Topbar } from './Topbar'
import { Sidebar } from './Sidebar'

interface AppShellProps {
  children: React.ReactNode
}

export function AppShell({ children }: AppShellProps) {
  return (
    <div className="min-h-screen bg-surface-secondary dark:bg-surface-dark">
      <Topbar />
      <div className="flex">
        <Sidebar />
        <main className="flex-1 md:ml-64 pt-6 pb-12">
          <div className="px-4 md:px-8 max-w-7xl mx-auto">{children}</div>
        </main>
      </div>
    </div>
  )
}
