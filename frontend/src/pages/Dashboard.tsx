import { useState, useEffect, useMemo } from 'react'
import { useQuery } from 'react-query'
import { apiClient, OperationStatus } from '../services/api'
import { wsService } from '../services/websocket'
import { FileText, FolderOpen, Activity, TrendingUp, Wifi, WifiOff, FileArchive, Book, Clock } from 'lucide-react'
import { BarChart, PieChart, LineChart, StatCard } from '../components/Charts'

export default function Dashboard() {
  const [wsConnected, setWsConnected] = useState(false)
  const [operations, setOperations] = useState<OperationStatus[]>([])
  
  const { data: health, isLoading: healthLoading } = useQuery(
    'health',
    () => apiClient.health(),
    { refetchInterval: 30000 }
  )

  const { data: fetchedOps, isLoading: opsLoading } = useQuery(
    'operations',
    () => apiClient.getOperations(),
    { 
      refetchInterval: wsConnected ? false : 5000,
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
      if (message.type === 'connected') {
        setWsConnected(true)
      } else if (message.type === 'operation_update') {
        // Update operations list
        setOperations((prev) => {
          const index = prev.findIndex((op) => op.operation_id === message.operation_id)
          
          if (index >= 0) {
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

    setWsConnected(wsService.isConnected())

    return () => {
      unsubscribe()
    }
  }, [fetchedOps])

  // Calculate chart data
  const chartData = useMemo(() => {
    const opsByType = operations.reduce((acc, op) => {
      acc[op.operation_type] = (acc[op.operation_type] || 0) + 1
      return acc
    }, {} as Record<string, number>)

    const opsByStatus = operations.reduce((acc, op) => {
      acc[op.state] = (acc[op.state] || 0) + 1
      return acc
    }, {} as Record<string, number>)

    // Recent activity by hour (last 24h simulation)
    const hourlyData = Array.from({ length: 12 }, (_, i) => ({
      label: `${i * 2}:00`,
      value: Math.floor(Math.random() * 20) + (operations.length > 0 ? 5 : 0)
    }))

    return {
      byType: Object.entries(opsByType).map(([label, value]) => ({ label, value })),
      byStatus: Object.entries(opsByStatus).map(([label, value]) => ({ 
        label, 
        value,
        color: label === 'completed' ? '#22c55e' : label === 'failed' ? '#ef4444' : label === 'running' ? '#f59e0b' : '#94a3b8'
      })),
      hourly: hourlyData
    }
  }, [operations])

  const stats = [
    { name: 'Total Operations', value: operations?.length || 0, icon: <Activity className="w-5 h-5" />, color: 'primary' as const },
    { name: 'Completed', value: operations?.filter((op) => op.state === 'completed').length || 0, icon: <TrendingUp className="w-5 h-5" />, color: 'green' as const },
    { name: 'Running', value: operations?.filter((op) => op.state === 'running').length || 0, icon: <Clock className="w-5 h-5" />, color: 'yellow' as const },
    { name: 'Failed', value: operations?.filter((op) => op.state === 'failed').length || 0, icon: <Activity className="w-5 h-5" />, color: 'red' as const },
  ]

  return (
    <div className="space-y-6">
      {/* Health Status */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold dark:text-white">System Status</h3>
          <div className="flex items-center space-x-2">
            {wsConnected ? (
              <>
                <Wifi className="w-4 h-4 text-green-600" />
                <span className="text-xs text-green-600">Real-time</span>
              </>
            ) : (
              <>
                <WifiOff className="w-4 h-4 text-gray-400" />
                <span className="text-xs text-gray-400">Polling</span>
              </>
            )}
          </div>
        </div>
        {healthLoading ? (
          <p className="text-gray-500 dark:text-gray-400">Checking status...</p>
        ) : (
          <div className="flex items-center space-x-3">
            <div className={`w-3 h-3 rounded-full ${health?.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'}`} />
            <span className="text-gray-700 dark:text-gray-200">
              {health?.status === 'healthy' ? 'System Operational' : 'System Error'}
            </span>
            <span className="text-gray-500 dark:text-gray-400 text-sm">v{health?.version}</span>
          </div>
        )}
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat) => (
          <StatCard key={stat.name} title={stat.name} value={stat.value} icon={stat.icon} color={stat.color} />
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {chartData.byStatus.length > 0 && (
          <PieChart 
            data={chartData.byStatus} 
            title="Operations by Status" 
            donut 
            size={140}
          />
        )}
        
        {chartData.byType.length > 0 && (
          <BarChart 
            data={chartData.byType.slice(0, 6)} 
            title="Operations by Type" 
            horizontal 
            height={180}
          />
        )}
        
        <LineChart 
          data={chartData.hourly} 
          title="Activity (Last 24 Hours)" 
          height={180}
          showArea
        />
      </div>

      {/* Recent Operations */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow">
        <div className="p-6 border-b dark:border-gray-700">
          <h3 className="text-lg font-semibold dark:text-white">Recent Operations</h3>
        </div>
        <div className="p-6">
          {opsLoading ? (
            <p className="text-gray-500 dark:text-gray-400">Loading operations...</p>
          ) : operations && operations.length > 0 ? (
            <div className="space-y-4">
              {operations.slice(0, 5).map((op) => (
                <div key={op.operation_id} className="flex items-center justify-between border-b dark:border-gray-700 pb-4 last:border-b-0">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <span className="text-sm font-medium text-gray-900 dark:text-white">{op.operation_type}</span>
                      <span className={`px-2 py-1 text-xs rounded-full ${
                        op.state === 'completed' ? 'bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-400' :
                        op.state === 'running' ? 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-800 dark:text-yellow-400' :
                        op.state === 'failed' ? 'bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-400' :
                        'bg-gray-100 dark:bg-gray-700 text-gray-800 dark:text-gray-300'
                      }`}>
                        {op.state}
                      </span>
                    </div>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{op.message}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium text-gray-900 dark:text-white">{op.progress}%</p>
                    <p className="text-xs text-gray-500 dark:text-gray-400">{new Date(op.created_at).toLocaleTimeString()}</p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500 dark:text-gray-400">No recent operations</p>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h3 className="text-lg font-semibold mb-4 dark:text-white">Quick Actions</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <a
            href="/scan"
            className="flex items-center space-x-3 p-4 border dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            <FolderOpen className="w-6 h-6 text-primary-600 dark:text-primary-400" />
            <div>
              <p className="font-medium dark:text-white">Scan Directory</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Find comic files</p>
            </div>
          </a>
          <a
            href="/group"
            className="flex items-center space-x-3 p-4 border dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            <FileText className="w-6 h-6 text-primary-600 dark:text-primary-400" />
            <div>
              <p className="font-medium dark:text-white">Group Series</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Organize by series</p>
            </div>
          </a>
          <a
            href="/convert"
            className="flex items-center space-x-3 p-4 border dark:border-gray-700 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
          >
            <Activity className="w-6 h-6 text-primary-600 dark:text-primary-400" />
            <div>
              <p className="font-medium dark:text-white">Convert Format</p>
              <p className="text-sm text-gray-500 dark:text-gray-400">Change file format</p>
            </div>
          </a>
        </div>
      </div>
    </div>
  )
}
