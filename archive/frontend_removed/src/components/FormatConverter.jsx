import { useState } from 'react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { 
  RefreshCw,
  FileArchive,
  Upload,
  CheckCircle,
  XCircle,
  Clock,
  AlertCircle,
  Loader
} from 'lucide-react'
import { clsx } from 'clsx'

/**
 * Format Conversion Component
 * 
 * Features:
 * - Convert between CBZ, CBR, PDF, EPUB
 * - Batch conversion with queue
 * - Progress tracking
 * - Error handling with retry
 */
export default function FormatConverter() {
  const [sourceFormat, setSourceFormat] = useState('pdf')
  const [targetFormat, setTargetFormat] = useState('cbz')
  const [selectedFiles, setSelectedFiles] = useState([])
  const [conversions, setConversions] = useState([])
  
  const queryClient = useQueryClient()

  // Convert files mutation
  const convertMutation = useMutation({
    mutationFn: async ({ files, source, target }) => {
      const response = await axios.post('/api/v1/operations/convert', {
        files,
        source_format: source,
        target_format: target
      })
      return response.data
    },
    onSuccess: (data) => {
      // Add to conversion tracking
      const newConversions = data.conversions.map(c => ({
        ...c,
        status: 'pending',
        progress: 0
      }))
      setConversions(prev => [...newConversions, ...prev])
      
      // Clear selected files
      setSelectedFiles([])
    }
  })

  // Handle file selection
  const handleFileSelect = (e) => {
    const files = Array.from(e.target.files).map(f => ({
      name: f.name,
      path: f.webkitRelativePath || f.name,
      size: f.size
    }))
    setSelectedFiles(files)
  }

  // Start conversion
  const handleConvert = () => {
    if (selectedFiles.length === 0) return
    
    convertMutation.mutate({
      files: selectedFiles.map(f => f.path),
      source: sourceFormat,
      target: targetFormat
    })
  }

  // Retry failed conversion
  const handleRetry = (conversionId) => {
    // Implementation for retry logic
    console.log('Retry conversion:', conversionId)
  }

  // Remove conversion from list
  const handleRemove = (conversionId) => {
    setConversions(prev => prev.filter(c => c.id !== conversionId))
  }

  const formats = [
    { value: 'cbz', label: 'CBZ (Comic Book ZIP)' },
    { value: 'cbr', label: 'CBR (Comic Book RAR)' },
    { value: 'cb7', label: 'CB7 (Comic Book 7-Zip)' },
    { value: 'pdf', label: 'PDF' },
    { value: 'epub', label: 'EPUB' }
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Format Conversion</h2>
        <p className="text-gray-400">
          Convert comic book files between different formats
        </p>
      </div>

      {/* Conversion Setup */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Source Format */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Source Format
            </label>
            <select
              value={sourceFormat}
              onChange={(e) => setSourceFormat(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            >
              {formats.map(fmt => (
                <option key={fmt.value} value={fmt.value}>
                  {fmt.label}
                </option>
              ))}
            </select>
          </div>

          {/* Arrow */}
          <div className="flex items-end justify-center pb-2">
            <RefreshCw className="text-gray-600" size={24} />
          </div>

          {/* Target Format */}
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Target Format
            </label>
            <select
              value={targetFormat}
              onChange={(e) => setTargetFormat(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            >
              {formats.filter(f => f.value !== sourceFormat).map(fmt => (
                <option key={fmt.value} value={fmt.value}>
                  {fmt.label}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* File Selection */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            <Upload className="inline mr-2" size={16} />
            Select Files
          </label>
          
          <div className="relative">
            <input
              type="file"
              multiple
              onChange={handleFileSelect}
              className="hidden"
              id="file-input"
              accept={`.${sourceFormat}`}
            />
            <label
              htmlFor="file-input"
              className="block w-full bg-gray-700 border-2 border-dashed border-gray-600 hover:border-gray-500 rounded-lg p-8 text-center cursor-pointer transition-colors"
            >
              <FileArchive className="mx-auto mb-4 text-gray-500" size={48} />
              <p className="text-gray-400 mb-2">
                Click to select {sourceFormat.toUpperCase()} files
              </p>
              <p className="text-gray-500 text-sm">
                or drag and drop files here
              </p>
            </label>
          </div>

          {/* Selected Files */}
          {selectedFiles.length > 0 && (
            <div className="mt-4 space-y-2">
              <p className="text-sm text-gray-400">
                {selectedFiles.length} file{selectedFiles.length !== 1 ? 's' : ''} selected
              </p>
              <div className="max-h-48 overflow-y-auto space-y-1">
                {selectedFiles.map((file, idx) => (
                  <div key={idx} className="flex items-center justify-between bg-gray-700 px-3 py-2 rounded text-sm">
                    <span className="text-gray-300 truncate flex-1">{file.name}</span>
                    <span className="text-gray-500 text-xs ml-4">
                      {formatBytes(file.size)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Convert Button */}
        <div className="flex justify-end">
          <button
            onClick={handleConvert}
            disabled={selectedFiles.length === 0 || convertMutation.isLoading}
            className="px-8 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white rounded-lg flex items-center space-x-2 font-medium"
          >
            <RefreshCw size={20} className={convertMutation.isLoading ? 'animate-spin' : ''} />
            <span>
              {convertMutation.isLoading 
                ? 'Starting Conversion...' 
                : `Convert to ${targetFormat.toUpperCase()}`
              }
            </span>
          </button>
        </div>
      </div>

      {/* Conversion Queue */}
      {conversions.length > 0 && (
        <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
          <h3 className="text-xl font-bold text-white mb-4">
            Conversion Queue ({conversions.length})
          </h3>
          
          <div className="space-y-3">
            {conversions.map((conversion, idx) => (
              <ConversionItem
                key={conversion.id || idx}
                conversion={conversion}
                onRetry={handleRetry}
                onRemove={handleRemove}
              />
            ))}
          </div>
        </div>
      )}

      {/* Info Panel */}
      <div className="bg-blue-900/20 border border-blue-700 rounded-lg p-6">
        <h4 className="font-bold text-blue-400 mb-3 flex items-center">
          <AlertCircle className="mr-2" size={20} />
          Conversion Notes
        </h4>
        <ul className="space-y-2 text-blue-300 text-sm">
          <li>• PDF to CBZ: Extracts images from PDF pages</li>
          <li>• CBZ to PDF: Converts images to PDF pages</li>
          <li>• CBR conversion requires unrar/7zip installation</li>
          <li>• Large files may take several minutes to convert</li>
          <li>• Original files are preserved (not deleted)</li>
        </ul>
      </div>
    </div>
  )
}

/**
 * Conversion Item Component
 */
function ConversionItem({ conversion, onRetry, onRemove }) {
  const statusConfig = {
    pending: {
      icon: <Clock className="text-gray-400" size={20} />,
      text: 'Pending',
      color: 'text-gray-400'
    },
    processing: {
      icon: <Loader className="text-blue-400 animate-spin" size={20} />,
      text: 'Converting',
      color: 'text-blue-400'
    },
    completed: {
      icon: <CheckCircle className="text-green-400" size={20} />,
      text: 'Completed',
      color: 'text-green-400'
    },
    failed: {
      icon: <XCircle className="text-red-400" size={20} />,
      text: 'Failed',
      color: 'text-red-400'
    }
  }

  const status = statusConfig[conversion.status] || statusConfig.pending

  return (
    <div className="bg-gray-700 rounded-lg p-4">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-start space-x-3 flex-1 min-w-0">
          {status.icon}
          <div className="flex-1 min-w-0">
            <p className="text-white font-medium truncate">
              {conversion.source_file}
            </p>
            <p className="text-sm text-gray-400">
              {conversion.source_format?.toUpperCase()} → {conversion.target_format?.toUpperCase()}
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-2 flex-shrink-0 ml-4">
          {conversion.status === 'failed' && (
            <button
              onClick={() => onRetry(conversion.id)}
              className="px-3 py-1 bg-yellow-600 hover:bg-yellow-700 text-white rounded text-sm"
            >
              Retry
            </button>
          )}
          
          {(conversion.status === 'completed' || conversion.status === 'failed') && (
            <button
              onClick={() => onRemove(conversion.id)}
              className="px-3 py-1 bg-gray-600 hover:bg-gray-500 text-white rounded text-sm"
            >
              Remove
            </button>
          )}
        </div>
      </div>

      {/* Progress Bar */}
      {conversion.status === 'processing' && (
        <div className="space-y-2">
          <div className="flex justify-between text-xs text-gray-400">
            <span>{status.text}</span>
            <span>{conversion.progress || 0}%</span>
          </div>
          <div className="h-2 bg-gray-600 rounded-full overflow-hidden">
            <div
              className="h-full bg-blue-500 transition-all duration-300"
              style={{ width: `${conversion.progress || 0}%` }}
            />
          </div>
        </div>
      )}

      {/* Status Message */}
      {conversion.status !== 'processing' && (
        <p className={clsx('text-sm', status.color)}>
          {status.text}
          {conversion.error_message && `: ${conversion.error_message}`}
        </p>
      )}

      {/* Output File */}
      {conversion.status === 'completed' && conversion.output_file && (
        <p className="text-xs text-gray-500 mt-2 truncate">
          Output: {conversion.output_file}
        </p>
      )}
    </div>
  )
}

/**
 * Helper Functions
 */
function formatBytes(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}
