import { useState } from 'react'
import { Play, StopCircle, Loader2 } from 'lucide-react'
import { useWebSocket } from '../hooks/useWebSocket'
import axios from 'axios'

export default function Operations() {
  const [formData, setFormData] = useState({
    source_dir: '',
    dest_dir: '',
    grouping_method: 'word_based',
    threshold: 85,
    dry_run: true,
  })
  const [operation, setOperation] = useState(null)
  const [progress, setProgress] = useState(0)
  const [logs, setLogs] = useState([])
  
  const { subscribe, isConnected } = useWebSocket()

  // Subscribe to WebSocket messages
  useState(() => {
    const unsubscribe = subscribe((message) => {
      switch (message.type) {
        case 'progress':
          setProgress(message.progress)
          break
        case 'log':
          setLogs(prev => [...prev, message.message])
          break
        case 'complete':
          setOperation(prev => ({ ...prev, status: 'completed' }))
          break
        case 'error':
          setLogs(prev => [...prev, `ERROR: ${message.error}`])
          setOperation(prev => ({ ...prev, status: 'failed' }))
          break
      }
    })
    
    return unsubscribe
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    
    try {
      const response = await axios.post('/api/v1/operations/organize', formData)
      setOperation(response.data)
      setProgress(0)
      setLogs([`Operation ${response.data.operation_id} started`])
    } catch (error) {
      console.error('Failed to start operation:', error)
      setLogs(prev => [...prev, `ERROR: ${error.message}`])
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Operations</h2>
        <p className="text-gray-400">
          Organize and manage your comic book collection
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Configuration Form */}
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-xl font-bold text-white mb-4">Configure Operation</h3>
          
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Source Directory
              </label>
              <input
                type="text"
                value={formData.source_dir}
                onChange={(e) => setFormData({...formData, source_dir: e.target.value})}
                className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
                placeholder="/path/to/comics"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Destination Directory
              </label>
              <input
                type="text"
                value={formData.dest_dir}
                onChange={(e) => setFormData({...formData, dest_dir: e.target.value})}
                className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
                placeholder="/path/to/organized"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Grouping Method
              </label>
              <select
                value={formData.grouping_method}
                onChange={(e) => setFormData({...formData, grouping_method: e.target.value})}
                className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
              >
                <option value="simple">Simple</option>
                <option value="union_find">Union Find</option>
                <option value="word_based">Word Based</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Similarity Threshold: {formData.threshold}%
              </label>
              <input
                type="range"
                min="0"
                max="100"
                value={formData.threshold}
                onChange={(e) => setFormData({...formData, threshold: parseInt(e.target.value)})}
                className="w-full"
              />
            </div>

            <div className="flex items-center">
              <input
                type="checkbox"
                checked={formData.dry_run}
                onChange={(e) => setFormData({...formData, dry_run: e.target.checked})}
                className="mr-2"
              />
              <label className="text-sm text-gray-300">
                Dry Run (simulate without changes)
              </label>
            </div>

            <button
              type="submit"
              disabled={!isConnected || (operation && operation.status === 'running')}
              className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white font-medium py-3 px-6 rounded-lg flex items-center justify-center space-x-2"
            >
              {operation?.status === 'running' ? (
                <>
                  <Loader2 className="animate-spin" size={20} />
                  <span>Running...</span>
                </>
              ) : (
                <>
                  <Play size={20} />
                  <span>Start Operation</span>
                </>
              )}
            </button>
          </form>
        </div>

        {/* Progress and Logs */}
        <div className="space-y-6">
          {/* Progress Bar */}
          {operation && (
            <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
              <h3 className="text-xl font-bold text-white mb-4">Progress</h3>
              
              <div className="mb-4">
                <div className="flex justify-between text-sm text-gray-400 mb-2">
                  <span>Operation: {operation.operation_id?.slice(0, 8)}...</span>
                  <span>{progress}%</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-4">
                  <div
                    className="bg-blue-600 h-4 rounded-full transition-all duration-300"
                    style={{ width: `${progress}%` }}
                  />
                </div>
              </div>
              
              <div className="text-sm">
                <p className="text-gray-400">Status: <span className="text-white">{operation.status}</span></p>
              </div>
            </div>
          )}

          {/* Logs */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-xl font-bold text-white mb-4">Operation Logs</h3>
            
            <div className="bg-gray-900 rounded p-4 h-64 overflow-y-auto font-mono text-sm">
              {logs.length === 0 ? (
                <p className="text-gray-500">No logs yet...</p>
              ) : (
                logs.map((log, index) => (
                  <div key={index} className="text-gray-300 mb-1">
                    {log}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
