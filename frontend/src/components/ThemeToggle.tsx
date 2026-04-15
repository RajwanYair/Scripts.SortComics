import React from 'react'
import { Sun, Moon, Monitor } from 'lucide-react'
import { useTheme } from '../hooks/useTheme'

interface ThemeToggleProps {
  variant?: 'button' | 'dropdown'
  className?: string
}

export function ThemeToggle({ variant = 'button', className = '' }: ThemeToggleProps) {
  const { theme, setTheme, isDark, isSystem } = useTheme()

  if (variant === 'dropdown') {
    return (
      <div className={`relative inline-block ${className}`}>
        <select
          value={theme}
          onChange={(e) => setTheme(e.target.value as 'light' | 'dark' | 'system')}
          className="appearance-none bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 px-3 py-2 pr-8 rounded-lg cursor-pointer focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          <option value="light">☀️ Light</option>
          <option value="dark">🌙 Dark</option>
          <option value="system">💻 System</option>
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center pr-2 pointer-events-none">
          <svg className="w-4 h-4 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </div>
    )
  }

  // Button variant - cycles through light -> dark -> system
  const getIcon = () => {
    if (isSystem) return Monitor
    if (isDark) return Moon
    return Sun
  }

  const getLabel = () => {
    if (isSystem) return 'System theme'
    if (isDark) return 'Dark mode'
    return 'Light mode'
  }

  const Icon = getIcon()

  return (
    <button
      onClick={() => {
        const next = theme === 'light' ? 'dark' : theme === 'dark' ? 'system' : 'light'
        setTheme(next)
      }}
      className={`
        p-2 rounded-lg transition-colors
        bg-gray-100 dark:bg-gray-700 
        hover:bg-gray-200 dark:hover:bg-gray-600
        text-gray-700 dark:text-gray-200
        focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 dark:focus:ring-offset-gray-800
        ${className}
      `}
      title={getLabel()}
      aria-label={getLabel()}
    >
      <Icon className="w-5 h-5" />
    </button>
  )
}

// Icon-only variant with tooltip
export function ThemeToggleCompact({ className = '' }: { className?: string }) {
  const { theme, setTheme, isDark, isSystem } = useTheme()

  const themes = [
    { value: 'light', icon: Sun, label: 'Light' },
    { value: 'dark', icon: Moon, label: 'Dark' },
    { value: 'system', icon: Monitor, label: 'System' }
  ] as const

  return (
    <div className={`flex items-center gap-1 p-1 bg-gray-100 dark:bg-gray-700 rounded-lg ${className}`}>
      {themes.map(({ value, icon: Icon, label }) => (
        <button
          key={value}
          onClick={() => setTheme(value)}
          className={`
            p-1.5 rounded-md transition-all
            ${theme === value 
              ? 'bg-white dark:bg-gray-600 text-primary-600 dark:text-primary-400 shadow-sm' 
              : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200'
            }
          `}
          title={label}
          aria-label={`${label} theme`}
        >
          <Icon className="w-4 h-4" />
        </button>
      ))}
    </div>
  )
}
