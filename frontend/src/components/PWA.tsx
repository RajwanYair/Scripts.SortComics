import React from 'react'
import { Download, X, RefreshCw, Wifi, WifiOff } from 'lucide-react'
import { usePWA, useInstallPrompt } from '../hooks/usePWA'

/**
 * Install prompt banner that appears when app is installable
 */
export function PWAInstallBanner() {
  const { showPrompt, install, dismiss } = useInstallPrompt()

  if (!showPrompt) return null

  return (
    <div className="fixed bottom-4 left-4 right-4 md:left-auto md:right-4 md:w-96 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 p-4 z-50 animate-slide-up">
      <button
        onClick={dismiss}
        className="absolute top-2 right-2 p-1 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300"
        aria-label="Dismiss"
      >
        <X className="w-4 h-4" />
      </button>

      <div className="flex items-start gap-3">
        <div className="flex-shrink-0 w-12 h-12 bg-primary-100 dark:bg-primary-900 rounded-lg flex items-center justify-center">
          <Download className="w-6 h-6 text-primary-600 dark:text-primary-400" />
        </div>

        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-gray-900 dark:text-white">
            Install Comic Sorter
          </h3>
          <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
            Install for faster access, offline support, and a native app experience
          </p>

          <button
            onClick={install}
            className="mt-3 px-4 py-2 bg-primary-600 text-white text-sm font-medium rounded-lg hover:bg-primary-700 transition-colors"
          >
            Install App
          </button>
        </div>
      </div>
    </div>
  )
}

/**
 * Update available banner
 */
export function PWAUpdateBanner() {
  const { isUpdateAvailable, applyUpdate } = usePWA()

  if (!isUpdateAvailable) return null

  return (
    <div className="fixed top-4 left-4 right-4 md:left-auto md:right-4 md:w-96 bg-blue-50 dark:bg-blue-900/50 border border-blue-200 dark:border-blue-700 rounded-lg p-4 z-50 animate-slide-down">
      <div className="flex items-center gap-3">
        <RefreshCw className="w-5 h-5 text-blue-600 dark:text-blue-400" />
        <div className="flex-1">
          <p className="text-sm font-medium text-blue-800 dark:text-blue-200">
            A new version is available
          </p>
        </div>
        <button
          onClick={applyUpdate}
          className="px-3 py-1.5 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
        >
          Update
        </button>
      </div>
    </div>
  )
}

/**
 * Offline indicator
 */
export function OfflineIndicator() {
  const { isOnline } = usePWA()

  if (isOnline) return null

  return (
    <div className="fixed bottom-4 right-4 bg-amber-100 dark:bg-amber-900/50 border border-amber-300 dark:border-amber-700 rounded-lg px-4 py-2 z-50 flex items-center gap-2 animate-fade-in">
      <WifiOff className="w-4 h-4 text-amber-600 dark:text-amber-400" />
      <span className="text-sm font-medium text-amber-800 dark:text-amber-200">
        You're offline
      </span>
    </div>
  )
}

/**
 * Connection status indicator (small)
 */
export function ConnectionStatus() {
  const { isOnline } = usePWA()

  return (
    <div className="flex items-center gap-1.5 text-xs">
      {isOnline ? (
        <>
          <Wifi className="w-3.5 h-3.5 text-green-500" />
          <span className="text-gray-500 dark:text-gray-400">Online</span>
        </>
      ) : (
        <>
          <WifiOff className="w-3.5 h-3.5 text-amber-500" />
          <span className="text-amber-600 dark:text-amber-400">Offline</span>
        </>
      )}
    </div>
  )
}

/**
 * PWA status in settings/config page
 */
export function PWAStatus() {
  const { isInstalled, isOnline, isUpdateAvailable, applyUpdate, clearCache } = usePWA()

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 space-y-4">
      <h3 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
        <Download className="w-5 h-5 text-primary-600" />
        App Status
      </h3>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-600 dark:text-gray-400">Installation</span>
          <span className={`text-sm font-medium ${isInstalled ? 'text-green-600' : 'text-gray-500'}`}>
            {isInstalled ? 'Installed' : 'Web browser'}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-600 dark:text-gray-400">Connection</span>
          <span className={`text-sm font-medium ${isOnline ? 'text-green-600' : 'text-amber-600'}`}>
            {isOnline ? 'Online' : 'Offline'}
          </span>
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm text-gray-600 dark:text-gray-400">Updates</span>
          {isUpdateAvailable ? (
            <button
              onClick={applyUpdate}
              className="text-sm font-medium text-blue-600 hover:text-blue-700"
            >
              Update available - Click to install
            </button>
          ) : (
            <span className="text-sm font-medium text-green-600">Up to date</span>
          )}
        </div>
      </div>

      <div className="pt-3 border-t dark:border-gray-700">
        <button
          onClick={clearCache}
          className="text-sm text-gray-500 hover:text-gray-700 dark:text-gray-400 dark:hover:text-gray-200"
        >
          Clear cached data
        </button>
      </div>
    </div>
  )
}
