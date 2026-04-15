import { useState, useEffect, useCallback } from 'react'

interface PWAState {
  isInstallable: boolean
  isInstalled: boolean
  isOnline: boolean
  isUpdateAvailable: boolean
  registration: ServiceWorkerRegistration | null
}

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>
  userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>
}

let deferredPrompt: BeforeInstallPromptEvent | null = null

/**
 * Hook to manage PWA installation and updates
 */
export function usePWA() {
  const [state, setState] = useState<PWAState>({
    isInstallable: false,
    isInstalled: window.matchMedia('(display-mode: standalone)').matches,
    isOnline: navigator.onLine,
    isUpdateAvailable: false,
    registration: null
  })

  // Handle online/offline status
  useEffect(() => {
    const handleOnline = () => setState(s => ({ ...s, isOnline: true }))
    const handleOffline = () => setState(s => ({ ...s, isOnline: false }))

    window.addEventListener('online', handleOnline)
    window.addEventListener('offline', handleOffline)

    return () => {
      window.removeEventListener('online', handleOnline)
      window.removeEventListener('offline', handleOffline)
    }
  }, [])

  // Handle install prompt
  useEffect(() => {
    const handleBeforeInstall = (e: Event) => {
      e.preventDefault()
      deferredPrompt = e as BeforeInstallPromptEvent
      setState(s => ({ ...s, isInstallable: true }))
    }

    const handleAppInstalled = () => {
      deferredPrompt = null
      setState(s => ({ ...s, isInstallable: false, isInstalled: true }))
    }

    window.addEventListener('beforeinstallprompt', handleBeforeInstall)
    window.addEventListener('appinstalled', handleAppInstalled)

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstall)
      window.removeEventListener('appinstalled', handleAppInstalled)
    }
  }, [])

  // Register service worker
  useEffect(() => {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js')
        .then(registration => {
          setState(s => ({ ...s, registration }))

          // Check for updates
          registration.addEventListener('updatefound', () => {
            const newWorker = registration.installing
            if (newWorker) {
              newWorker.addEventListener('statechange', () => {
                if (newWorker.state === 'installed' && navigator.serviceWorker.controller) {
                  setState(s => ({ ...s, isUpdateAvailable: true }))
                }
              })
            }
          })
        })
        .catch(error => {
          console.error('[PWA] Service worker registration failed:', error)
        })
    }
  }, [])

  // Prompt user to install
  const promptInstall = useCallback(async (): Promise<boolean> => {
    if (!deferredPrompt) return false

    deferredPrompt.prompt()
    const { outcome } = await deferredPrompt.userChoice
    deferredPrompt = null
    setState(s => ({ ...s, isInstallable: false }))

    return outcome === 'accepted'
  }, [])

  // Apply update
  const applyUpdate = useCallback(() => {
    if (state.registration?.waiting) {
      state.registration.waiting.postMessage({ type: 'SKIP_WAITING' })
      window.location.reload()
    }
  }, [state.registration])

  // Clear cache
  const clearCache = useCallback(async () => {
    if ('caches' in window) {
      const names = await caches.keys()
      await Promise.all(names.map(name => caches.delete(name)))
    }
    if (state.registration?.active) {
      state.registration.active.postMessage({ type: 'CLEAR_CACHE' })
    }
  }, [state.registration])

  return {
    ...state,
    promptInstall,
    applyUpdate,
    clearCache
  }
}

/**
 * Component to show install prompt
 */
export function useInstallPrompt() {
  const { isInstallable, isInstalled, promptInstall } = usePWA()
  const [dismissed, setDismissed] = useState(false)

  const showPrompt = isInstallable && !isInstalled && !dismissed

  const dismiss = useCallback(() => {
    setDismissed(true)
    // Remember dismissal for this session
    sessionStorage.setItem('pwa-prompt-dismissed', 'true')
  }, [])

  useEffect(() => {
    if (sessionStorage.getItem('pwa-prompt-dismissed')) {
      setDismissed(true)
    }
  }, [])

  return {
    showPrompt,
    install: promptInstall,
    dismiss
  }
}
