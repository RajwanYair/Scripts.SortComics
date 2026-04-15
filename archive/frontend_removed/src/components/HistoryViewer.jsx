import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { 
  History,
  RotateCcw,
  AlertTriangle,
  CheckCircle,
  XCircle,
  Clock,
  ChevronDown,
  ChevronRight,
  Download,
  Filter,
  Calendar
} from 'lucide-react'
import { clsx } from 'clsx'

/**
 * History Viewer Component
 * 
 * Features:
 * - Operation history list with pagination
 * - Operation details view
 * - Undo/rollback functionality
 * - Filter by status and date
 * - Export history
 */
export default function HistoryViewer() {
  const [selectedOperation, setSelectedOperation] = useState(null)
  const [filterStatus, setFilterStatus] = useState('all')
  const [filterDate, setFilterDate] = useState('all')
  const [showUndoConfirm, setShowUndoConfirm] = useState(false)
  const [page, setPage] = useState(1)
  const pageSize = 20
  
  const queryClient = useQueryClient()

  // Fetch operation history
  const { data: history, isLoading } = useQuery({
    queryKey: ['history', page, filterStatus, filterDate],
    queryFn: async () => {
      const params = {
        page,
        page_size: pageSize,
      }
      
      if (filterStatus !== 'all') {
        params.status = filterStatus
      }
      
      if (filterDate !== 'all') {
        const now = new Date()
        if (filterDate === 'today') {
          params.after = new Date(now.setHours(0, 0, 0, 0)).toISOString()
        } else if (filterDate === 'week') {
          params.after = new Date(now.setDate(now.getDate() - 7)).toISOString()
        } else if (filterDate === 'month') {
          params.after = new Date(now.setMonth(now.getMonth() - 1)).toISOString()
        }
      }
      
      const response = await axios.get('/api/v1/history', { params })
      return response.data
    }
  })

  // Undo operation mutation
  const undoMutation = useMutation({
    mutationFn: async (operationId) => {
      const response = await axios.post(`/api/v1/history/${operationId}/undo`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['history'])
      setShowUndoConfirm(false)
      setSelectedOperation(null)
    }
  })

  // Export history
  const handleExport = async () => {
    try {
      const response = await axios.get('/api/v1/history/export', {
        responseType: 'blob'
      })
      
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `history_${new Date().toISOString()}.json`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (error) {
      console.error('Export failed:', error)
    }
  }

  // Confirm undo
  const handleUndo = () => {
    if (selectedOperation) {
      undoMutation.mutate(selectedOperation.id)
    }
  }

  const operations = history?.operations || []
  const totalPages = Math.ceil((history?.total || 0) / pageSize)

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Operation History</h2>
          <p className="text-gray-400">
            View and manage past operations
          </p>
        </div>
        
        <button
          onClick={handleExport}
          className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded flex items-center space-x-2"
        >
          <Download size={16} />
          <span>Export</span>
        </button>
      </div>

      {/* Filters */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        <div className="flex items-center space-x-4">
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              <Filter className="inline mr-2" size={16} />
              Status Filter
            </label>
            <select
              value={filterStatus}
              onChange={(e) => {
                setFilterStatus(e.target.value)
                setPage(1)
              }}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            >
              <option value="all">All Status</option>
              <option value="success">Success</option>
              <option value="failed">Failed</option>
              <option value="partial">Partial</option>
            </select>
          </div>
          
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              <Calendar className="inline mr-2" size={16} />
              Date Range
            </label>
            <select
              value={filterDate}
              onChange={(e) => {
                setFilterDate(e.target.value)
                setPage(1)
              }}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            >
              <option value="all">All Time</option>
              <option value="today">Today</option>
              <option value="week">Last 7 Days</option>
              <option value="month">Last 30 Days</option>
            </select>
          </div>
        </div>
      </div>

      {/* Operations List */}
      {isLoading ? (
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <History className="animate-pulse mx-auto mb-4 text-blue-500" size={48} />
          <p className="text-gray-400">Loading history...</p>
        </div>
      ) : operations.length === 0 ? (
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <History className="mx-auto mb-4 text-gray-600" size={48} />
          <p className="text-gray-400 mb-2">No operations found</p>
          <p className="text-gray-500 text-sm">
            Operations will appear here once you start using the sorter
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* List */}
          <div className="space-y-4">
            {operations.map(op => (
              <OperationItem
                key={op.id}
                operation={op}
                isSelected={selectedOperation?.id === op.id}
                onClick={() => setSelectedOperation(op)}
              />
            ))}
            
            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-between pt-4">
                <button
                  onClick={() => setPage(p => Math.max(1, p - 1))}
                  disabled={page === 1}
                  className="px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 text-white rounded"
                >
                  Previous
                </button>
                
                <span className="text-gray-400">
                  Page {page} of {totalPages}
                </span>
                
                <button
                  onClick={() => setPage(p => Math.min(totalPages, p + 1))}
                  disabled={page === totalPages}
                  className="px-4 py-2 bg-gray-700 hover:bg-gray-600 disabled:bg-gray-800 text-white rounded"
                >
                  Next
                </button>
              </div>
            )}
          </div>

          {/* Details Panel */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            {selectedOperation ? (
              <OperationDetails
                operation={selectedOperation}
                onUndo={() => setShowUndoConfirm(true)}
              />
            ) : (
              <div className="text-center py-12">
                <History className="mx-auto mb-4 text-gray-600" size={48} />
                <p className="text-gray-400">Select an operation to view details</p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Undo Confirmation Dialog */}
      {showUndoConfirm && selectedOperation && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
          <div className="bg-gray-800 rounded-lg p-6 max-w-md border border-gray-700">
            <div className="flex items-start space-x-3 mb-4">
              <AlertTriangle className="text-yellow-500 flex-shrink-0 mt-1" size={24} />
              <div>
                <h3 className="text-xl font-bold text-white mb-2">Confirm Undo</h3>
                <p className="text-gray-400 text-sm mb-4">
                  This will undo the operation "{selectedOperation.operation_type}" 
                  which affected {selectedOperation.files_affected} file(s).
                </p>
                <p className="text-yellow-400 text-sm">
                  This action cannot be undone.
                </p>
              </div>
            </div>
            
            <div className="flex justify-end space-x-3">
              <button
                onClick={() => setShowUndoConfirm(false)}
                className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded"
              >
                Cancel
              </button>
              <button
                onClick={handleUndo}
                disabled={undoMutation.isLoading}
                className="px-4 py-2 bg-yellow-600 hover:bg-yellow-700 text-white rounded flex items-center space-x-2"
              >
                <RotateCcw size={16} />
                <span>{undoMutation.isLoading ? 'Undoing...' : 'Undo Operation'}</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

/**
 * Operation Item Component
 */
function OperationItem({ operation, isSelected, onClick }) {
  const statusIcon = {
    success: <CheckCircle className="text-green-400" size={20} />,
    failed: <XCircle className="text-red-400" size={20} />,
    partial: <AlertTriangle className="text-yellow-400" size={20} />
  }[operation.status]

  return (
    <div
      onClick={onClick}
      className={clsx(
        'p-4 rounded-lg border-2 cursor-pointer transition-colors',
        isSelected
          ? 'border-blue-500 bg-blue-900/20'
          : 'border-gray-700 bg-gray-800 hover:border-gray-600'
      )}
    >
      <div className="flex items-start justify-between mb-2">
        <div className="flex items-start space-x-3">
          {statusIcon}
          <div>
            <h4 className="font-bold text-white">{operation.operation_type}</h4>
            <p className="text-sm text-gray-400">
              {operation.files_affected} file{operation.files_affected !== 1 ? 's' : ''} affected
            </p>
          </div>
        </div>
        
        <div className="text-right">
          <div className="flex items-center space-x-1 text-xs text-gray-500">
            <Clock size={12} />
            <span>{formatDate(operation.timestamp)}</span>
          </div>
          {operation.duration && (
            <p className="text-xs text-gray-500 mt-1">
              {formatDuration(operation.duration)}
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

/**
 * Operation Details Component
 */
function OperationDetails({ operation, onUndo }) {
  const [showFiles, setShowFiles] = useState(false)

  return (
    <div className="space-y-6">
      <div>
        <h3 className="text-xl font-bold text-white mb-4">Operation Details</h3>
      </div>

      <div className="space-y-4">
        <div>
          <label className="text-xs text-gray-500 uppercase">Type</label>
          <p className="text-white">{operation.operation_type}</p>
        </div>

        <div>
          <label className="text-xs text-gray-500 uppercase">Status</label>
          <div className="flex items-center space-x-2 mt-1">
            {operation.status === 'success' && (
              <>
                <CheckCircle className="text-green-400" size={16} />
                <span className="text-green-400">Success</span>
              </>
            )}
            {operation.status === 'failed' && (
              <>
                <XCircle className="text-red-400" size={16} />
                <span className="text-red-400">Failed</span>
              </>
            )}
            {operation.status === 'partial' && (
              <>
                <AlertTriangle className="text-yellow-400" size={16} />
                <span className="text-yellow-400">Partial Success</span>
              </>
            )}
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="text-xs text-gray-500 uppercase">Files Affected</label>
            <p className="text-white text-lg">{operation.files_affected}</p>
          </div>

          <div>
            <label className="text-xs text-gray-500 uppercase">Duration</label>
            <p className="text-white text-lg">
              {formatDuration(operation.duration)}
            </p>
          </div>
        </div>

        <div>
          <label className="text-xs text-gray-500 uppercase">Timestamp</label>
          <p className="text-white">{new Date(operation.timestamp).toLocaleString()}</p>
        </div>

        {operation.error_message && (
          <div className="bg-red-900/20 border border-red-700 rounded p-3">
            <label className="text-xs text-red-500 uppercase">Error</label>
            <p className="text-red-400 text-sm mt-1">{operation.error_message}</p>
          </div>
        )}

        {/* Files List */}
        {operation.files && operation.files.length > 0 && (
          <div>
            <button
              onClick={() => setShowFiles(!showFiles)}
              className="flex items-center space-x-2 text-blue-400 hover:text-blue-300"
            >
              {showFiles ? <ChevronDown size={16} /> : <ChevronRight size={16} />}
              <span>Affected Files ({operation.files.length})</span>
            </button>
            
            {showFiles && (
              <div className="mt-2 space-y-1 max-h-64 overflow-y-auto">
                {operation.files.map((file, idx) => (
                  <div key={idx} className="text-sm text-gray-400 bg-gray-900 px-3 py-2 rounded">
                    {file}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Undo Button */}
      {operation.can_undo && (
        <div className="pt-4 border-t border-gray-700">
          <button
            onClick={onUndo}
            className="w-full bg-yellow-600 hover:bg-yellow-700 text-white py-3 rounded flex items-center justify-center space-x-2"
          >
            <RotateCcw size={16} />
            <span>Undo This Operation</span>
          </button>
        </div>
      )}
    </div>
  )
}

/**
 * Helper Functions
 */
function formatDate(timestamp) {
  const date = new Date(timestamp)
  const now = new Date()
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  const diffHours = Math.floor(diffMs / 3600000)
  const diffDays = Math.floor(diffMs / 86400000)

  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  if (diffHours < 24) return `${diffHours}h ago`
  if (diffDays < 7) return `${diffDays}d ago`
  
  return date.toLocaleDateString()
}

function formatDuration(seconds) {
  if (seconds < 60) return `${seconds}s`
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`
  return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`
}
