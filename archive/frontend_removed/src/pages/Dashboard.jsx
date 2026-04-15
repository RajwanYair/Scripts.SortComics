import { useQuery } from '@tanstack/react-query'
import { Activity, Cpu, HardDrive, Clock } from 'lucide-react'
import axios from 'axios'

export default function Dashboard() {
  const { data: status } = useQuery({
    queryKey: ['status'],
    queryFn: async () => {
      const response = await axios.get('/api/v1/status/info')
      return response.data
    },
    refetchInterval: 5000,
  })

  const { data: metrics } = useQuery({
    queryKey: ['metrics'],
    queryFn: async () => {
      const response = await axios.get('/api/v1/status/metrics')
      return response.data
    },
    refetchInterval: 2000,
  })

  const stats = [
    {
      name: 'CPU Usage',
      value: `${metrics?.cpu_percent?.toFixed(1) || 0}%`,
      icon: Cpu,
      color: 'bg-blue-600',
    },
    {
      name: 'Memory Usage',
      value: `${metrics?.memory?.percent?.toFixed(1) || 0}%`,
      icon: HardDrive,
      color: 'bg-green-600',
    },
    {
      name: 'Uptime',
      value: formatUptime(metrics?.uptime || 0),
      icon: Clock,
      color: 'bg-purple-600',
    },
    {
      name: 'Status',
      value: status?.status || 'Unknown',
      icon: Activity,
      color: 'bg-yellow-600',
    },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Dashboard</h2>
        <p className="text-gray-400">
          Monitor system performance and operation status
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <div
              key={stat.name}
              className="bg-gray-800 rounded-lg p-6 border border-gray-700"
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-gray-400 text-sm mb-1">{stat.name}</p>
                  <p className="text-2xl font-bold text-white">{stat.value}</p>
                </div>
                <div className={`${stat.color} p-3 rounded-lg`}>
                  <Icon className="text-white" size={24} />
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* System Info */}
      {status && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-xl font-bold text-white mb-4">System Information</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-gray-400 text-sm">System</p>
              <p className="text-white">{status.system}</p>
            </div>
            <div>
              <p className="text-gray-400 text-sm">Version</p>
              <p className="text-white">{status.version}</p>
            </div>
            <div>
              <p className="text-gray-400 text-sm">Python Version</p>
              <p className="text-white">{status.python_version}</p>
            </div>
            <div>
              <p className="text-gray-400 text-sm">Platform</p>
              <p className="text-white">{status.platform}</p>
            </div>
          </div>
        </div>
      )}

      {/* Recent Activity */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <h3 className="text-xl font-bold text-white mb-4">Recent Activity</h3>
        <div className="space-y-3">
          <div className="flex items-center justify-between p-3 bg-gray-700 rounded">
            <div>
              <p className="text-white font-medium">System Started</p>
              <p className="text-gray-400 text-sm">Backend is running</p>
            </div>
            <span className="text-green-500 text-sm">Active</span>
          </div>
        </div>
      </div>
    </div>
  )
}

function formatUptime(seconds) {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  
  if (hours > 0) {
    return `${hours}h ${minutes}m`
  }
  return `${minutes}m`
}
