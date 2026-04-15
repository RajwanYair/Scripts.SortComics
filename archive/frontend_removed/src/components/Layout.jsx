import { Link, useLocation } from 'react-router-dom'
import { Home, FileText, Settings, History, Play, FolderOpen, RefreshCw } from 'lucide-react'
import { useWebSocket } from '../hooks/useWebSocket'
import { clsx } from 'clsx'

export default function Layout({ children }) {
  const location = useLocation()
  const { isConnected } = useWebSocket()

  const navigation = [
    { name: 'Dashboard', path: '/', icon: Home },
    { name: 'Operations', path: '/operations', icon: Play },
    { name: 'Files', path: '/files', icon: FolderOpen },
    { name: 'Conversion', path: '/convert', icon: RefreshCw },
    { name: 'Config', path: '/config', icon: Settings },
    { name: 'History', path: '/history', icon: History },
  ]

  return (
    <div className="min-h-screen bg-gray-900">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <h1 className="text-2xl font-bold text-white">
                Comic Sorter
              </h1>
              <span className="ml-4 px-2 py-1 text-xs bg-blue-600 text-white rounded">
                v2.1.0-alpha
              </span>
            </div>
            
            {/* Connection Status */}
            <div className="flex items-center space-x-2">
              <div className={clsx(
                'w-2 h-2 rounded-full',
                isConnected ? 'bg-green-500' : 'bg-red-500'
              )} />
              <span className="text-sm text-gray-300">
                {isConnected ? 'Connected' : 'Disconnected'}
              </span>
            </div>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <aside className="w-64 bg-gray-800 min-h-[calc(100vh-4rem)] border-r border-gray-700">
          <nav className="p-4 space-y-2">
            {navigation.map((item) => {
              const Icon = item.icon
              const isActive = location.pathname === item.path
              
              return (
                <Link
                  key={item.path}
                  to={item.path}
                  className={clsx(
                    'flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors',
                    isActive
                      ? 'bg-blue-600 text-white'
                      : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                  )}
                >
                  <Icon size={20} />
                  <span>{item.name}</span>
                </Link>
              )
            })}
          </nav>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-8">
          {children}
        </main>
      </div>
    </div>
  )
}
