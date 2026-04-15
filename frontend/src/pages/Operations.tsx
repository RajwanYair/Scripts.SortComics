import { useState, useEffect } from 'react'
import { useQuery } from 'react-query'
import { apiClient, OperationStatus } from '../services/api'
import { wsService } from '../services/websocket'
import { Activity, Clock, CheckCircle, XCircle, Loader, Wifi, WifiOff } from 'lucide-react'

export default function Operations() {
  const [wsConnected, setWsConnected] = useState(false)
  const [operations, setOperations] = useState<OperationStatus[]>([])
  
  // Fetch initial operations (fallback for when WS not connected)
  const { data: fetchedOps, isLoading, refetch } = useQuery(
    'operations',
    () => apiClient.getOperations(),
    { 
      refetchInterval: wsConnected ? false : 5000,  // Only poll if WS disconnected
      onSuccess: (data) => {
        if (!wsConnected) {
          setOperations(data)
        }
      }
    }
  )

  useEffect(() => {
    // Load initial data
    if (fetchedOps) {
      setOperations(fetchedOps)
    }

    // Subscribe to WebSocket updates
    const unsubscribe = wsService.subscribe((message) => {
      console.log('Operations page received WS message:', message)
      
      if (message.type === 'connected') {
        setWsConnected(true)
      } else if (message.type === 'operation_update') {
        // Update the specific operation in the list
        setOperations((prev) => {
          const index = prev.findIndex((op) => op.operation_id === message.operation_id)
          
          if (index >= 0) {
            // Update existing operation
            const updated = [...prev]
            updated[index] = {
              ...updated[index],
              state: message.status as any || updated[index].state,
              progress: message.progress !== undefined ? message.progress : updated[index].progress,
              message: message.message || updated[index].message,
              updated_at: message.timestamp || new Date().toISOString(),
            }
            return updated
          } else if (message.operation_id) {
            // Add new operation
            return [...prev, {
              operation_id: message.operation_id,
              operation_type: message.operation_type || 'unknown',
              state: message.status as any || 'pending',
              progress: message.progress || 0,
              message: message.message || '',
              created_at: message.timestamp || new Date().toISOString(),
              updated_at: message.timestamp || new Date().toISOString(),
            }]
          }
          
          return prev
        })
      }
    })

    // Check initial connection status
    setWsConnected(wsService.isConnected())

    return () => {
      unsubscribe()
    }
  }, [fetchedOps])

  const getStateIcon = (state: string) => {
    switch (state) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-600" />
      case 'failed':
        return <XCircle className="w-5 h-5 text-red-600" />
      case 'running':
        return <Loader className="w-5 h-5 text-yellow-600 animate-spin" />
      default:
        return <Clock className="w-5 h-5 text-gray-600" />
    }
  }

  const getStateBadge = (state: string) => {
    const colors = {
      completed: 'bg-green-100 text-green-800',
      failed: 'bg-red-100 text-red-800',
      running: 'bg-yellow-100 text-yellow-800',
      pending: 'bg-gray-100 text-gray-800',
    }
    return colors[state as keyof typeof colors] || colors.pending
  }

  return (
    <div className="max-w-6xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg">
        <div className="p-6 border-b flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Activity className="w-6 h-6 text-primary-600" />
            <h2 className="text-2xl font-bold text-gray-900">Operation History</h2>
            <div className="flex items-center space-x-2 ml-4">
              {wsConnected ? (
                <>
                  <Wifi className="w-4 h-4 text-green-600" />
                  <span className="text-sm text-green-600">Live</span>
                </>
              ) : (
                <>
                  <WifiOff className="w-4 h-4 text-gray-400" />
                  <span className="text-sm text-gray-400">Polling</span>
                </>
              )}
            </div>
          </div>
          <button
            onClick={() => refetch()}
            className="px-4 py-2 text-sm font-medium text-primary-600 hover:bg-primary-50 rounded-lg transition-colors"
          >
            Refresh
          </button>
        </div>

        <div className="p-6">
          {isLoading ? (
            <div className="flex items-center justify-center py-12">
              <Loader className="w-8 h-8 text-primary-600 animate-spin" />
              <span className="ml-3 text-gray-600">Loading operations...</span>
            </div>
          ) : operations && operations.length > 0 ? (
            <div className="space-y-4">
              {operations.map((op) => (
                <div
                  key={op.operation_id}
                  className="border rounded-lg p-6 hover:shadow-md transition-shadow"
                >
                  <div className="flex items-start justify-between">
                    <div className="flex items-start space-x-4 flex-1">
                      <div className="mt-1">{getStateIcon(op.state)}</div>
                      <div className="flex-1">
                        <div className="flex items-center space-x-3 mb-2">
                          <h3 className="text-lg font-semibold text-gray-900">
                            {op.operation_type}
                          </h3>
                          <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStateBadge(op.state)}`}>
                            {op.state}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600 mb-3">{op.message}</p>
                        <div className="flex items-center space-x-6 text-sm text-gray-500">
                          <div className="flex items-center space-x-2">
                            <Clock className="w-4 h-4" />
                            <span>Started: {new Date(op.created_at).toLocaleString()}</span>
                          </div>
                          <div>
                            <span>Updated: {new Date(op.updated_at).toLocaleString()}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                    <div className="text-right ml-4">
                      <div className="text-2xl font-bold text-primary-600">{op.progress}%</div>
                      <div className="w-32 h-2 bg-gray-200 rounded-full mt-2">
                        <div
                          className="h-full bg-primary-600 rounded-full transition-all"
                          style={{ width: `${op.progress}%` }}
                        />
                      </div>
                    </div>
                  </div>
                  {op.error && (
                    <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded text-sm text-red-800">
                      <strong>Error:</strong> {op.error}
                    </div>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12">
              <Activity className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">No operations yet</p>
              <p className="text-sm text-gray-500 mt-2">
                Start by scanning a directory or performing an operation
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
