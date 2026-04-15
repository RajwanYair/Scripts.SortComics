import { useState, useCallback } from 'react'
import { useMutation } from 'react-query'
import { apiClient, ScanRequest } from '../services/api'
import { FolderOpen, Search, CheckCircle, XCircle } from 'lucide-react'
import { useCtrlEnter } from '../hooks/useKeyboardShortcuts'
import { ShortcutBadge } from '../components/KeyboardShortcuts'

export default function Scanner() {
  const [path, setPath] = useState('')
  const [recursive, setRecursive] = useState(true)
  const [fileTypes, setFileTypes] = useState<string[]>(['.cbz', '.cbr', '.pdf', '.epub'])

  const scanMutation = useMutation((request: ScanRequest) => apiClient.scan(request))

  const handleScan = useCallback(async () => {
    if (!path || scanMutation.isLoading) return
    try {
      await scanMutation.mutateAsync({
        path,
        recursive,
        file_types: fileTypes,
      })
    } catch (error) {
      console.error('Scan failed:', error)
    }
  }, [path, recursive, fileTypes, scanMutation])

  const handleFormSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    handleScan()
  }

  // Keyboard shortcut: Ctrl+Enter to start scan
  useCtrlEnter(handleScan)

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg p-8">
        <div className="flex items-center space-x-3 mb-6">
          <FolderOpen className="w-8 h-8 text-primary-600" />
          <h2 className="text-2xl font-bold text-gray-900">Scan Directory</h2>
        </div>

        <form onSubmit={handleFormSubmit} className="space-y-6">
          {/* Directory Path */}
          <div>
            <label htmlFor="path" className="block text-sm font-medium text-gray-700 mb-2">
              Directory Path
            </label>
            <input
              type="text"
              id="path"
              value={path}
              onChange={(e) => setPath(e.target.value)}
              placeholder="C:\Comics or /home/user/comics"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              required
            />
          </div>

          {/* Options */}
          <div className="space-y-4">
            <div className="flex items-center">
              <input
                type="checkbox"
                id="recursive"
                checked={recursive}
                onChange={(e) => setRecursive(e.target.checked)}
                className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
              />
              <label htmlFor="recursive" className="ml-2 block text-sm text-gray-700">
                Scan subdirectories recursively
              </label>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                File Types
              </label>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {['.cbz', '.cbr', '.pdf', '.epub'].map((type) => (
                  <label key={type} className="flex items-center">
                    <input
                      type="checkbox"
                      checked={fileTypes.includes(type)}
                      onChange={(e) => {
                        if (e.target.checked) {
                          setFileTypes([...fileTypes, type])
                        } else {
                          setFileTypes(fileTypes.filter((t) => t !== type))
                        }
                      }}
                      className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
                    />
                    <span className="ml-2 text-sm text-gray-700">{type}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={scanMutation.isLoading || !path}
            className="w-full flex items-center justify-center space-x-2 px-6 py-3 bg-primary-600 text-white font-medium rounded-lg hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            title="Start scan (Ctrl+Enter)"
          >
            <Search className="w-5 h-5" />
            <span>{scanMutation.isLoading ? 'Scanning...' : 'Start Scan'}</span>
            <ShortcutBadge keys="Ctrl+↵" className="hidden sm:inline-flex" />
          </button>
        </form>

        {/* Results */}
        {scanMutation.isSuccess && scanMutation.data && (
          <div className="mt-8 p-6 bg-green-50 border border-green-200 rounded-lg">
            <div className="flex items-start space-x-3">
              <CheckCircle className="w-6 h-6 text-green-600 mt-1" />
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-green-900 mb-2">Scan Complete</h3>
                <p className="text-green-800">
                  Found {scanMutation.data.total_files} files
                </p>
                {scanMutation.data.message && (
                  <p className="text-sm text-green-700 mt-2">{scanMutation.data.message}</p>
                )}
              </div>
            </div>
          </div>
        )}

        {scanMutation.isError && (
          <div className="mt-8 p-6 bg-red-50 border border-red-200 rounded-lg">
            <div className="flex items-start space-x-3">
              <XCircle className="w-6 h-6 text-red-600 mt-1" />
              <div className="flex-1">
                <h3 className="text-lg font-semibold text-red-900 mb-2">Scan Failed</h3>
                <p className="text-red-800">
                  {scanMutation.error instanceof Error ? scanMutation.error.message : 'An error occurred'}
                </p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
