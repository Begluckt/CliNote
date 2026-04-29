'use client'

import { useState, useEffect } from 'react'
import { Moon, Sun, Globe } from 'lucide-react'
import { Button } from '@/components/ui/button'

type Language = 'en' | 'pt' | 'es'

export function Topbar() {
  const [darkMode, setDarkMode] = useState(false)
  const [language, setLanguage] = useState<Language>('en')
  const [doctorName, setDoctorName] = useState('Dr. Smith')

  useEffect(() => {
    // Check system preference and localStorage
    const isDark =
      localStorage.getItem('theme') === 'dark' ||
      (!localStorage.getItem('theme') &&
        window.matchMedia('(prefers-color-scheme: dark)').matches)
    setDarkMode(isDark)
    updateTheme(isDark)

    // Load language preference
    const savedLanguage = (localStorage.getItem('language') as Language) || 'en'
    setLanguage(savedLanguage)

    // Load doctor name from localStorage
    const savedDoctor = localStorage.getItem('doctorName')
    if (savedDoctor) setDoctorName(savedDoctor)
  }, [])

  const updateTheme = (isDark: boolean) => {
    if (isDark) {
      document.documentElement.setAttribute('data-theme', 'dark')
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.removeAttribute('data-theme')
      document.documentElement.classList.remove('dark')
    }
  }

  const toggleDarkMode = () => {
    const newDarkMode = !darkMode
    setDarkMode(newDarkMode)
    localStorage.setItem('theme', newDarkMode ? 'dark' : 'light')
    updateTheme(newDarkMode)
  }

  const handleLanguageChange = (lang: Language) => {
    setLanguage(lang)
    localStorage.setItem('language', lang)
  }

  return (
    <div className="border-b border-border bg-white dark:bg-surface-dark">
      <div className="flex h-16 items-center justify-between px-6">
        <div className="flex items-center gap-3">
          <div className="text-2xl font-bold text-primary">Q</div>
          <div className="text-lg font-semibold text-navy dark:text-white">
            WellQ
          </div>
        </div>

        <div className="flex items-center gap-4">
          {/* Language Switcher */}
          <div className="flex gap-2 border-r border-border pr-4">
            {(['en', 'pt', 'es'] as Language[]).map((lang) => (
              <button
                key={lang}
                onClick={() => handleLanguageChange(lang)}
                className={`text-xs font-medium px-2 py-1 rounded transition ${
                  language === lang
                    ? 'bg-primary text-white'
                    : 'text-navy dark:text-gray-300 hover:bg-surface-secondary dark:hover:bg-gray-800'
                }`}
              >
                {lang.toUpperCase()}
              </button>
            ))}
          </div>

          {/* Dark Mode Toggle */}
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleDarkMode}
            title={darkMode ? 'Light mode' : 'Dark mode'}
          >
            {darkMode ? (
              <Sun className="h-5 w-5 text-warning" />
            ) : (
              <Moon className="h-5 w-5 text-navy" />
            )}
          </Button>

          {/* Doctor Name */}
          <div className="px-4 py-2 bg-surface-secondary dark:bg-gray-800 rounded-button text-sm font-medium text-navy dark:text-white">
            {doctorName}
          </div>
        </div>
      </div>
    </div>
  )
}
