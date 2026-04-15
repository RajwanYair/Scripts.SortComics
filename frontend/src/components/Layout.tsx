import { Outlet, Link, useLocation } from 'react-router-dom'
import { Home, Scan, FolderTree, FileSwap, Settings, Activity, Cloud, Menu, X, Wand2, Keyboard } from 'lucide-react'
import { useEffect, useState } from 'react'
import { wsService } from '../services/websocket'
import { ThemeToggleCompact } from './ThemeToggle'
import { useKeyboardShortcutsHelp } from './KeyboardShortcuts'
import { SkipToContent } from '../utils/accessibility'

export default function Layout() {
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const shortcutsHelp = useKeyboardShortcutsHelp()

  useEffect(() => {
    // Connect WebSocket on mount
    wsService.connect()
    return () => wsService.disconnect()
  }, [])

  // Close sidebar on route change (mobile)
  useEffect(() => {
    setSidebarOpen(false)
  }, [location.pathname])

  const navigation = [
    { name: 'Dashboard', href: '/', icon: Home },
    { name: 'Scan Files', href: '/scan', icon: Scan },
    { name: 'Group Series', href: '/group', icon: FolderTree },
    { name: 'Convert Format', href: '/convert', icon: FileSwap },
    { name: 'Normalizer', href: '/normalizer', icon: Wand2 },
    { name: 'Cloud Storage', href: '/cloud', icon: Cloud },
    { name: 'Configuration', href: '/config', icon: Settings },
    { name: 'Operations', href: '/operations', icon: Activity },
  ]

  return (
    <div className="flex h-screen bg-gray-100 dark:bg-gray-900">
      {/* Skip to main content link for keyboard users */}
      <SkipToContent targetId="main-content" />

      {/* Mobile sidebar backdrop */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* Sidebar */}
      <nav
        aria-label="Main navigation"
        className={`
          fixed inset-y-0 left-0 z-50 w-64 bg-white dark:bg-gray-800 shadow-lg transform transition-transform duration-300 ease-in-out lg:relative lg:translate-x-0
          ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}
        `}
      >
        <div className="flex items-center justify-between h-20 border-b dark:border-gray-700 px-4">
          <h1 className="text-2xl font-bold text-primary-600 dark:text-primary-400">Comic Sorter</h1>
          <button 
            onClick={() => setSidebarOpen(false)}
            className="lg:hidden p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700"
          >
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>
        <nav className="mt-4 px-2">
          {navigation.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.href
            return (
              <Link
                key={item.name}
                to={item.href}
                className={`flex items-center px-4 py-3 my-1 rounded-lg text-gray-700 dark:text-gray-200 hover:bg-primary-50 dark:hover:bg-primary-900/30 hover:text-primary-600 dark:hover:text-primary-400 transition-colors ${
                  isActive ? 'bg-primary-100 dark:bg-primary-900/50 text-primary-600 dark:text-primary-400' : ''
                }`}
              >
                <Icon className="w-5 h-5 mr-3" />
                <span className="font-medium">{item.name}</span>
              </Link>
            )
          })}
        </nav>
        
        {/* Sidebar footer */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t dark:border-gray-700">
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-500 dark:text-gray-400">v2.1.0</span>
            <ThemeToggleCompact />
          </div>
        </div>
      </nav>

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-white dark:bg-gray-800 shadow-sm" role="banner">
          <div className="px-4 lg:px-8 py-4 flex items-center gap-4">
            <button 
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2"
              aria-label="Open navigation menu"
              aria-expanded={sidebarOpen}
              aria-controls="main-navigation"
            >
              <Menu className="w-5 h-5 text-gray-500 dark:text-gray-400" aria-hidden="true" />
            </button>
            <h1 className="text-xl font-semibold text-gray-800 dark:text-white flex-1">
              {navigation.find((item) => item.href === location.pathname)?.name || 'Comic Book Sorter'}
            </h1>
            {/* Keyboard shortcuts button */}
            <button
              onClick={shortcutsHelp.open}
              className="hidden sm:flex items-center gap-1.5 px-3 py-1.5 text-xs text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-200 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors focus-visible:ring-2 focus-visible:ring-primary-500 focus-visible:ring-offset-2"
              aria-label="Open keyboard shortcuts help"
            >
              <Keyboard className="w-4 h-4" aria-hidden="true" />
              <span>Shortcuts</span>
              <kbd className="ml-1 px-1.5 py-0.5 bg-gray-100 dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded text-xs font-mono">
                Ctrl+/
              </kbd>
            </button>
          </div>
        </header>

        {/* Page content */}
        <main id="main-content" className="flex-1 overflow-x-hidden overflow-y-auto bg-gray-100 dark:bg-gray-900 p-4 lg:p-8" role="main">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
