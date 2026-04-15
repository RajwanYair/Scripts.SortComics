import { useEffect, useCallback, useRef } from 'react'

type KeyHandler = (event: KeyboardEvent) => void

interface ShortcutConfig {
  key: string
  ctrl?: boolean
  shift?: boolean
  alt?: boolean
  meta?: boolean
  handler: KeyHandler
  description?: string
  enabled?: boolean
}

interface UseKeyboardShortcutsOptions {
  enabled?: boolean
  preventDefault?: boolean
  stopPropagation?: boolean
}

/**
 * Hook to register keyboard shortcuts
 * 
 * @example
 * useKeyboardShortcuts([
 *   { key: 's', ctrl: true, handler: handleSave, description: 'Save' },
 *   { key: 'Enter', ctrl: true, handler: handleRun, description: 'Run' },
 *   { key: 'Escape', handler: handleClose, description: 'Close' }
 * ])
 */
export function useKeyboardShortcuts(
  shortcuts: ShortcutConfig[],
  options: UseKeyboardShortcutsOptions = {}
) {
  const { enabled = true, preventDefault = true, stopPropagation = false } = options

  const handleKeyDown = useCallback(
    (event: KeyboardEvent) => {
      if (!enabled) return

      // Don't trigger shortcuts when typing in inputs/textareas (unless explicitly allowed)
      const target = event.target as HTMLElement
      const isTyping = ['INPUT', 'TEXTAREA', 'SELECT'].includes(target.tagName) || 
                       target.isContentEditable

      for (const shortcut of shortcuts) {
        // Skip disabled shortcuts
        if (shortcut.enabled === false) continue

        // Check if all modifier keys match
        const ctrlMatch = !!shortcut.ctrl === (event.ctrlKey || event.metaKey)
        const shiftMatch = !!shortcut.shift === event.shiftKey
        const altMatch = !!shortcut.alt === event.altKey

        // Check if the key matches
        const keyMatch = event.key.toLowerCase() === shortcut.key.toLowerCase() ||
                        event.code.toLowerCase() === shortcut.key.toLowerCase()

        if (ctrlMatch && shiftMatch && altMatch && keyMatch) {
          // For shortcuts with modifiers, always trigger (even in inputs)
          // For single keys like Escape, only trigger if not typing
          if (shortcut.ctrl || shortcut.alt || shortcut.meta || !isTyping) {
            if (preventDefault) event.preventDefault()
            if (stopPropagation) event.stopPropagation()
            shortcut.handler(event)
            return
          }
        }
      }
    },
    [shortcuts, enabled, preventDefault, stopPropagation]
  )

  useEffect(() => {
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [handleKeyDown])
}

/**
 * Hook for a single keyboard shortcut
 */
export function useKeyboardShortcut(
  key: string,
  handler: KeyHandler,
  options: { ctrl?: boolean; shift?: boolean; alt?: boolean; enabled?: boolean } = {}
) {
  useKeyboardShortcuts([{ key, handler, ...options }], { enabled: options.enabled })
}

/**
 * Hook for Escape key handler
 */
export function useEscapeKey(handler: KeyHandler, enabled = true) {
  useKeyboardShortcut('Escape', handler, { enabled })
}

/**
 * Hook for Ctrl+Enter handler
 */
export function useCtrlEnter(handler: KeyHandler, enabled = true) {
  useKeyboardShortcut('Enter', handler, { ctrl: true, enabled })
}

/**
 * Hook for Ctrl+S handler (common for save)
 */
export function useCtrlS(handler: KeyHandler, enabled = true) {
  useKeyboardShortcut('s', handler, { ctrl: true, enabled })
}

// Global shortcuts registry for help modal
const globalShortcutsRef: { current: ShortcutConfig[] } = { current: [] }

export function registerGlobalShortcuts(shortcuts: ShortcutConfig[]) {
  globalShortcutsRef.current = shortcuts
}

export function getGlobalShortcuts(): ShortcutConfig[] {
  return globalShortcutsRef.current
}

/**
 * Format shortcut key combination for display
 */
export function formatShortcut(shortcut: ShortcutConfig): string {
  const parts: string[] = []
  
  // Use ⌘ for Mac, Ctrl for others
  const isMac = typeof navigator !== 'undefined' && navigator.platform.includes('Mac')
  
  if (shortcut.ctrl) parts.push(isMac ? '⌘' : 'Ctrl')
  if (shortcut.alt) parts.push(isMac ? '⌥' : 'Alt')
  if (shortcut.shift) parts.push('Shift')
  
  // Format key name
  let keyName = shortcut.key
  switch (shortcut.key.toLowerCase()) {
    case 'escape': keyName = 'Esc'; break
    case 'enter': keyName = '↵'; break
    case 'arrowup': keyName = '↑'; break
    case 'arrowdown': keyName = '↓'; break
    case 'arrowleft': keyName = '←'; break
    case 'arrowright': keyName = '→'; break
    case 'backspace': keyName = '⌫'; break
    case 'delete': keyName = 'Del'; break
    case ' ': keyName = 'Space'; break
    default: keyName = shortcut.key.toUpperCase()
  }
  
  parts.push(keyName)
  return parts.join(isMac ? '' : '+')
}
