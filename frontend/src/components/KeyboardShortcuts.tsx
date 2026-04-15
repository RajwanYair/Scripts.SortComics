import React, { useState, useEffect } from 'react'
import { XMarkIcon, KeyIcon } from '@heroicons/react/24/outline'
import { useKeyboardShortcuts, formatShortcut } from '../hooks/useKeyboardShortcuts'

interface ShortcutCategory {
  name: string
  shortcuts: Array<{
    keys: string
    description: string
  }>
}

const shortcutCategories: ShortcutCategory[] = [
  {
    name: 'General',
    shortcuts: [
      { keys: 'Ctrl+/', description: 'Show keyboard shortcuts' },
      { keys: 'Esc', description: 'Close modals and dialogs' },
      { keys: 'Ctrl+S', description: 'Save current configuration' },
    ]
  },
  {
    name: 'Navigation',
    shortcuts: [
      { keys: 'Ctrl+1', description: 'Go to Dashboard' },
      { keys: 'Ctrl+2', description: 'Go to Scanner' },
      { keys: 'Ctrl+3', description: 'Go to Grouper' },
      { keys: 'Ctrl+4', description: 'Go to Converter' },
      { keys: 'Ctrl+5', description: 'Go to Normalizer' },
    ]
  },
  {
    name: 'Actions',
    shortcuts: [
      { keys: 'Ctrl+Enter', description: 'Run/Execute current action' },
      { keys: 'Ctrl+R', description: 'Refresh data' },
      { keys: 'Ctrl+Shift+C', description: 'Clear current input' },
    ]
  },
  {
    name: 'Theme',
    shortcuts: [
      { keys: 'Ctrl+Shift+L', description: 'Toggle light mode' },
      { keys: 'Ctrl+Shift+D', description: 'Toggle dark mode' },
    ]
  }
]

interface KeyboardShortcutsModalProps {
  isOpen: boolean
  onClose: () => void
}

export function KeyboardShortcutsModal({ isOpen, onClose }: KeyboardShortcutsModalProps) {
  // Close on Escape
  useKeyboardShortcuts([
    { key: 'Escape', handler: onClose }
  ], { enabled: isOpen })

  if (!isOpen) return null

  return (
    <div 
      className="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
      onClick={onClose}
    >
      <div 
        className="bg-white dark:bg-gray-800 rounded-lg shadow-xl max-w-2xl w-full mx-4 max-h-[80vh] overflow-hidden"
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between p-4 border-b dark:border-gray-700">
          <div className="flex items-center gap-2">
            <KeyIcon className="h-5 w-5 text-blue-500" />
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              Keyboard Shortcuts
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-1 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-full transition-colors"
          >
            <XMarkIcon className="h-5 w-5 text-gray-500" />
          </button>
        </div>

        <div className="p-4 overflow-y-auto max-h-[calc(80vh-80px)]">
          <div className="grid gap-6 md:grid-cols-2">
            {shortcutCategories.map((category) => (
              <div key={category.name}>
                <h3 className="text-sm font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wider mb-3">
                  {category.name}
                </h3>
                <div className="space-y-2">
                  {category.shortcuts.map((shortcut, idx) => (
                    <div 
                      key={idx}
                      className="flex items-center justify-between py-1.5"
                    >
                      <span className="text-gray-700 dark:text-gray-300 text-sm">
                        {shortcut.description}
                      </span>
                      <kbd className="px-2 py-1 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded text-xs font-mono text-gray-700 dark:text-gray-300 shadow-sm">
                        {shortcut.keys}
                      </kbd>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="p-4 border-t dark:border-gray-700 bg-gray-50 dark:bg-gray-900/50">
          <p className="text-xs text-gray-500 dark:text-gray-400 text-center">
            Press <kbd className="px-1.5 py-0.5 bg-gray-200 dark:bg-gray-700 rounded text-xs font-mono">Esc</kbd> to close
          </p>
        </div>
      </div>
    </div>
  )
}

/**
 * Hook to show keyboard shortcuts help modal
 */
export function useKeyboardShortcutsHelp() {
  const [isOpen, setIsOpen] = useState(false)

  // Ctrl+/ or Ctrl+? to show help
  useKeyboardShortcuts([
    { 
      key: '/', 
      ctrl: true, 
      handler: () => setIsOpen(true),
      description: 'Show keyboard shortcuts'
    },
    { 
      key: '?', 
      ctrl: true, 
      handler: () => setIsOpen(true),
      description: 'Show keyboard shortcuts'
    }
  ])

  return {
    isOpen,
    open: () => setIsOpen(true),
    close: () => setIsOpen(false),
    toggle: () => setIsOpen(prev => !prev)
  }
}

/**
 * Shortcut indicator badge for buttons
 */
interface ShortcutBadgeProps {
  keys: string
  className?: string
}

export function ShortcutBadge({ keys, className = '' }: ShortcutBadgeProps) {
  return (
    <kbd className={`ml-2 px-1.5 py-0.5 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded text-xs font-mono text-gray-500 dark:text-gray-400 ${className}`}>
      {keys}
    </kbd>
  )
}
