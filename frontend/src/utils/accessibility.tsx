import React, { useRef, useEffect, useCallback } from 'react'

/**
 * Accessibility utilities and hooks for the Comic Sorter application
 */

// Screen reader only text (visually hidden but readable by screen readers)
export const srOnly: React.CSSProperties = {
  position: 'absolute',
  width: '1px',
  height: '1px',
  padding: 0,
  margin: '-1px',
  overflow: 'hidden',
  clip: 'rect(0, 0, 0, 0)',
  whiteSpace: 'nowrap',
  border: 0
}

/**
 * Component for screen-reader-only text
 */
export function ScreenReaderOnly({ children }: { children: React.ReactNode }) {
  return <span style={srOnly}>{children}</span>
}

/**
 * Skip to main content link for keyboard navigation
 */
export function SkipToContent({ targetId = 'main-content' }: { targetId?: string }) {
  return (
    <a
      href={`#${targetId}`}
      className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-[100] focus:px-4 focus:py-2 focus:bg-primary-600 focus:text-white focus:rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
    >
      Skip to main content
    </a>
  )
}

/**
 * Hook to trap focus within a modal/dialog
 */
export function useFocusTrap(isActive: boolean) {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!isActive || !containerRef.current) return

    const container = containerRef.current
    const focusableElements = container.querySelectorAll<HTMLElement>(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    )
    
    if (focusableElements.length === 0) return

    const firstElement = focusableElements[0]
    const lastElement = focusableElements[focusableElements.length - 1]

    // Focus first element when trap activates
    firstElement.focus()

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key !== 'Tab') return

      if (e.shiftKey) {
        // Shift + Tab
        if (document.activeElement === firstElement) {
          e.preventDefault()
          lastElement.focus()
        }
      } else {
        // Tab
        if (document.activeElement === lastElement) {
          e.preventDefault()
          firstElement.focus()
        }
      }
    }

    container.addEventListener('keydown', handleKeyDown)
    return () => container.removeEventListener('keydown', handleKeyDown)
  }, [isActive])

  return containerRef
}

/**
 * Hook to restore focus when a component unmounts
 */
export function useRestoreFocus() {
  const previousFocusRef = useRef<HTMLElement | null>(null)

  useEffect(() => {
    previousFocusRef.current = document.activeElement as HTMLElement

    return () => {
      if (previousFocusRef.current && typeof previousFocusRef.current.focus === 'function') {
        previousFocusRef.current.focus()
      }
    }
  }, [])
}

/**
 * Hook to announce messages to screen readers
 */
export function useAnnounce() {
  const announce = useCallback((message: string, priority: 'polite' | 'assertive' = 'polite') => {
    const announcer = document.createElement('div')
    announcer.setAttribute('role', 'status')
    announcer.setAttribute('aria-live', priority)
    announcer.setAttribute('aria-atomic', 'true')
    Object.assign(announcer.style, srOnly)
    
    document.body.appendChild(announcer)
    
    // Small delay to ensure the element is in the DOM before updating
    setTimeout(() => {
      announcer.textContent = message
    }, 100)
    
    // Remove after announcement
    setTimeout(() => {
      document.body.removeChild(announcer)
    }, 1000)
  }, [])

  return announce
}

/**
 * Hook for roving tabindex (for lists, toolbars, etc.)
 */
export function useRovingTabIndex<T extends HTMLElement>(
  items: React.RefObject<T>[],
  options: { orientation?: 'horizontal' | 'vertical' | 'both' } = {}
) {
  const { orientation = 'vertical' } = options
  const [activeIndex, setActiveIndex] = React.useState(0)

  const handleKeyDown = useCallback((e: React.KeyboardEvent) => {
    const isVertical = orientation === 'vertical' || orientation === 'both'
    const isHorizontal = orientation === 'horizontal' || orientation === 'both'

    let newIndex = activeIndex

    if ((e.key === 'ArrowDown' && isVertical) || (e.key === 'ArrowRight' && isHorizontal)) {
      e.preventDefault()
      newIndex = (activeIndex + 1) % items.length
    } else if ((e.key === 'ArrowUp' && isVertical) || (e.key === 'ArrowLeft' && isHorizontal)) {
      e.preventDefault()
      newIndex = (activeIndex - 1 + items.length) % items.length
    } else if (e.key === 'Home') {
      e.preventDefault()
      newIndex = 0
    } else if (e.key === 'End') {
      e.preventDefault()
      newIndex = items.length - 1
    }

    if (newIndex !== activeIndex) {
      setActiveIndex(newIndex)
      items[newIndex]?.current?.focus()
    }
  }, [activeIndex, items, orientation])

  return { activeIndex, setActiveIndex, handleKeyDown }
}

/**
 * Accessible icon button component
 */
interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  icon: React.ReactNode
  label: string
  showLabel?: boolean
}

export function IconButton({ icon, label, showLabel = false, className = '', ...props }: IconButtonProps) {
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={`inline-flex items-center justify-center gap-2 ${className}`}
      {...props}
    >
      {icon}
      {showLabel ? (
        <span>{label}</span>
      ) : (
        <ScreenReaderOnly>{label}</ScreenReaderOnly>
      )}
    </button>
  )
}

/**
 * Accessible progress bar component
 */
interface ProgressBarProps {
  value: number
  max?: number
  label: string
  showLabel?: boolean
  className?: string
}

export function ProgressBar({ value, max = 100, label, showLabel = false, className = '' }: ProgressBarProps) {
  const percentage = Math.round((value / max) * 100)

  return (
    <div className={className}>
      {showLabel && (
        <div className="flex justify-between text-sm mb-1">
          <span className="text-gray-700 dark:text-gray-300">{label}</span>
          <span className="text-gray-500">{percentage}%</span>
        </div>
      )}
      <div
        role="progressbar"
        aria-valuenow={value}
        aria-valuemin={0}
        aria-valuemax={max}
        aria-label={label}
        className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2 overflow-hidden"
      >
        <div
          className="bg-primary-600 h-full rounded-full transition-all duration-300"
          style={{ width: `${percentage}%` }}
        />
      </div>
      {!showLabel && <ScreenReaderOnly>{`${label}: ${percentage}%`}</ScreenReaderOnly>}
    </div>
  )
}

/**
 * Accessible loading spinner
 */
interface SpinnerProps {
  size?: 'sm' | 'md' | 'lg'
  label?: string
  className?: string
}

export function Spinner({ size = 'md', label = 'Loading', className = '' }: SpinnerProps) {
  const sizes = {
    sm: 'w-4 h-4',
    md: 'w-6 h-6',
    lg: 'w-8 h-8'
  }

  return (
    <div role="status" aria-label={label} className={`inline-flex items-center ${className}`}>
      <svg
        className={`animate-spin ${sizes[size]} text-primary-600`}
        xmlns="http://www.w3.org/2000/svg"
        fill="none"
        viewBox="0 0 24 24"
        aria-hidden="true"
      >
        <circle
          className="opacity-25"
          cx="12"
          cy="12"
          r="10"
          stroke="currentColor"
          strokeWidth="4"
        />
        <path
          className="opacity-75"
          fill="currentColor"
          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
        />
      </svg>
      <ScreenReaderOnly>{label}</ScreenReaderOnly>
    </div>
  )
}

/**
 * Accessible badge/tag component
 */
interface BadgeProps {
  children: React.ReactNode
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info'
  className?: string
}

export function Badge({ children, variant = 'default', className = '' }: BadgeProps) {
  const variants = {
    default: 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-200',
    success: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
    warning: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200',
    error: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200',
    info: 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
  }

  return (
    <span
      className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${variants[variant]} ${className}`}
    >
      {children}
    </span>
  )
}

/**
 * Focus visible ring styles for custom focus indicators
 */
export const focusRing = 'focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-gray-800'

/**
 * Add focus-visible class to tailwind for keyboard-only focus styles
 */
export const focusVisibleClasses = {
  ring: 'focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2',
  outline: 'focus-visible:outline-2 focus-visible:outline-primary-500 focus-visible:outline-offset-2',
  border: 'focus-visible:border-primary-500 focus-visible:border-2'
}
