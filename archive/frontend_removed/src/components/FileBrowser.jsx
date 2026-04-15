import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { 
  Folder, 
  File, 
  ChevronRight, 
  ChevronDown, 
  Search,
  Filter,
  RefreshCw,
  CheckSquare,
  Square,
  HardDrive,
  Archive
} from 'lucide-react'
import { clsx } from 'clsx'

/**
 * File Browser Component
 * 
 * Features:
 * - Hierarchical file tree
 * - Directory navigation
 * - File type filtering
 * - Search functionality
 * - Multi-select support
 * - File details panel
 */
export default function FileBrowser() {
  const [currentPath, setCurrentPath] = useState('')
  const [expandedDirs, setExpandedDirs] = useState(new Set())
  const [selectedFiles, setSelectedFiles] = useState(new Set())
  const [searchQuery, setSearchQuery] = useState('')
  const [filterExtension, setFilterExtension] = useState('all')
  
  const queryClient = useQueryClient()

  // Fetch files from current directory
  const { data: files, isLoading, error, refetch } = useQuery({
    queryKey: ['files', currentPath],
    queryFn: async () => {
      if (!currentPath) return { files: [], total: 0 }
      
      const response = await axios.get('/api/v1/files/scan', {
        params: { directory: currentPath }
      })
      return response.data
    },
    enabled: !!currentPath,
  })

  // Filter files based on search and extension
  const filteredFiles = files?.files?.filter(file => {
    const matchesSearch = !searchQuery || 
      file.filename.toLowerCase().includes(searchQuery.toLowerCase())
    
    const matchesFilter = filterExtension === 'all' || 
      file.filename.toLowerCase().endsWith(`.${filterExtension}`)
    
    return matchesSearch && matchesFilter
  }) || []

  // Group files by directory
  const fileTree = buildFileTree(filteredFiles)

  // Toggle directory expansion
  const toggleDir = (path) => {
    const newExpanded = new Set(expandedDirs)
    if (newExpanded.has(path)) {
      newExpanded.delete(path)
    } else {
      newExpanded.add(path)
    }
    setExpandedDirs(newExpanded)
  }

  // Toggle file selection
  const toggleFileSelection = (fileId) => {
    const newSelected = new Set(selectedFiles)
    if (newSelected.has(fileId)) {
      newSelected.delete(fileId)
    } else {
      newSelected.add(fileId)
    }
    setSelectedFiles(newSelected)
  }

  // Select all visible files
  const selectAll = () => {
    const allIds = new Set(filteredFiles.map(f => f.path))
    setSelectedFiles(allIds)
  }

  // Clear selection
  const clearSelection = () => {
    setSelectedFiles(new Set())
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-3xl font-bold text-white mb-2">Files</h2>
        <p className="text-gray-400">
          Browse and manage your comic book files
        </p>
      </div>

      {/* Directory Input and Controls */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700 space-y-4">
        <div className="flex space-x-4">
          {/* Path Input */}
          <div className="flex-1">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              <HardDrive className="inline mr-2" size={16} />
              Directory Path
            </label>
            <div className="flex space-x-2">
              <input
                type="text"
                value={currentPath}
                onChange={(e) => setCurrentPath(e.target.value)}
                className="flex-1 bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
                placeholder="/path/to/comics"
              />
              <button
                onClick={() => refetch()}
                disabled={!currentPath}
                className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white px-6 py-2 rounded flex items-center space-x-2"
              >
                <RefreshCw size={16} />
                <span>Scan</span>
              </button>
            </div>
          </div>

          {/* Search */}
          <div className="w-64">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              <Search className="inline mr-2" size={16} />
              Search
            </label>
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
              placeholder="Search files..."
            />
          </div>

          {/* Filter */}
          <div className="w-48">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              <Filter className="inline mr-2" size={16} />
              File Type
            </label>
            <select
              value={filterExtension}
              onChange={(e) => setFilterExtension(e.target.value)}
              className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
            >
              <option value="all">All Files</option>
              <option value="cbz">CBZ</option>
              <option value="cbr">CBR</option>
              <option value="cb7">CB7</option>
              <option value="pdf">PDF</option>
              <option value="epub">EPUB</option>
            </select>
          </div>
        </div>

        {/* Selection Controls */}
        {filteredFiles.length > 0 && (
          <div className="flex items-center justify-between pt-4 border-t border-gray-700">
            <div className="flex items-center space-x-4">
              <button
                onClick={selectAll}
                className="text-blue-400 hover:text-blue-300 flex items-center space-x-2"
              >
                <CheckSquare size={16} />
                <span>Select All ({filteredFiles.length})</span>
              </button>
              {selectedFiles.size > 0 && (
                <button
                  onClick={clearSelection}
                  className="text-gray-400 hover:text-gray-300 flex items-center space-x-2"
                >
                  <Square size={16} />
                  <span>Clear Selection</span>
                </button>
              )}
            </div>
            <div className="text-gray-400">
              {selectedFiles.size > 0 && (
                <span>{selectedFiles.size} file{selectedFiles.size !== 1 ? 's' : ''} selected</span>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Loading State */}
      {isLoading && (
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <RefreshCw className="animate-spin mx-auto mb-4 text-blue-500" size={48} />
          <p className="text-gray-400">Scanning directory...</p>
        </div>
      )}

      {/* Error State */}
      {error && (
        <div className="bg-red-900/20 border border-red-700 rounded-lg p-6">
          <p className="text-red-400">
            Error loading files: {error.message}
          </p>
        </div>
      )}

      {/* File Tree */}
      {!isLoading && !error && filteredFiles.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Tree View */}
          <div className="lg:col-span-2 bg-gray-800 rounded-lg p-6 border border-gray-700">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-bold text-white">
                Files ({filteredFiles.length})
              </h3>
              <div className="text-sm text-gray-400">
                {formatBytes(files?.total_size || 0)}
              </div>
            </div>

            <div className="space-y-1 max-h-[600px] overflow-y-auto">
              {filteredFiles.map((file) => (
                <FileItem
                  key={file.path}
                  file={file}
                  isSelected={selectedFiles.has(file.path)}
                  onToggle={() => toggleFileSelection(file.path)}
                />
              ))}
            </div>
          </div>

          {/* Details Panel */}
          <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
            <h3 className="text-lg font-bold text-white mb-4">Details</h3>
            
            {selectedFiles.size === 0 ? (
              <p className="text-gray-400 text-center py-8">
                Select a file to view details
              </p>
            ) : selectedFiles.size === 1 ? (
              <FileDetails 
                file={filteredFiles.find(f => selectedFiles.has(f.path))} 
              />
            ) : (
              <MultiSelectDetails 
                count={selectedFiles.size}
                files={filteredFiles.filter(f => selectedFiles.has(f.path))}
              />
            )}
          </div>
        </div>
      )}

      {/* Empty State */}
      {!isLoading && !error && currentPath && filteredFiles.length === 0 && (
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <Archive className="mx-auto mb-4 text-gray-600" size={48} />
          <p className="text-gray-400 mb-2">No files found</p>
          <p className="text-gray-500 text-sm">
            {searchQuery || filterExtension !== 'all' 
              ? 'Try adjusting your search or filter'
              : 'The directory is empty or contains no supported files'
            }
          </p>
        </div>
      )}

      {/* Initial State */}
      {!currentPath && (
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <HardDrive className="mx-auto mb-4 text-gray-600" size={48} />
          <p className="text-gray-400 mb-2">Enter a directory path to start</p>
          <p className="text-gray-500 text-sm">
            Browse and manage your comic book collection
          </p>
        </div>
      )}
    </div>
  )
}

/**
 * Individual File Item Component
 */
function FileItem({ file, isSelected, onToggle }) {
  const ext = file.filename.split('.').pop().toLowerCase()
  const icon = getFileIcon(ext)
  
  return (
    <div
      onClick={onToggle}
      className={clsx(
        'flex items-center space-x-3 px-3 py-2 rounded cursor-pointer transition-colors',
        isSelected 
          ? 'bg-blue-600 text-white' 
          : 'hover:bg-gray-700 text-gray-300'
      )}
    >
      <div className="flex-shrink-0">
        {isSelected ? (
          <CheckSquare size={16} className="text-white" />
        ) : (
          <Square size={16} className="text-gray-500" />
        )}
      </div>
      
      <div className="flex-shrink-0">
        {icon}
      </div>
      
      <div className="flex-1 min-w-0">
        <p className="truncate text-sm">{file.filename}</p>
      </div>
      
      <div className="flex-shrink-0 text-xs text-gray-500">
        {formatBytes(file.size)}
      </div>
    </div>
  )
}

/**
 * File Details Component
 */
function FileDetails({ file }) {
  if (!file) return null
  
  const ext = file.filename.split('.').pop().toUpperCase()
  
  return (
    <div className="space-y-4">
      <div>
        <label className="text-xs text-gray-500 uppercase">Filename</label>
        <p className="text-white text-sm break-words">{file.filename}</p>
      </div>
      
      <div>
        <label className="text-xs text-gray-500 uppercase">Path</label>
        <p className="text-gray-400 text-xs break-all">{file.path}</p>
      </div>
      
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-xs text-gray-500 uppercase">Type</label>
          <p className="text-white text-sm">{ext}</p>
        </div>
        
        <div>
          <label className="text-xs text-gray-500 uppercase">Size</label>
          <p className="text-white text-sm">{formatBytes(file.size)}</p>
        </div>
      </div>
      
      {file.modified && (
        <div>
          <label className="text-xs text-gray-500 uppercase">Modified</label>
          <p className="text-white text-sm">
            {new Date(file.modified).toLocaleString()}
          </p>
        </div>
      )}
    </div>
  )
}

/**
 * Multi-Select Details Component
 */
function MultiSelectDetails({ count, files }) {
  const totalSize = files.reduce((sum, f) => sum + (f.size || 0), 0)
  const extensions = [...new Set(files.map(f => f.filename.split('.').pop().toUpperCase()))]
  
  return (
    <div className="space-y-4">
      <div>
        <label className="text-xs text-gray-500 uppercase">Selected Files</label>
        <p className="text-white text-2xl font-bold">{count}</p>
      </div>
      
      <div>
        <label className="text-xs text-gray-500 uppercase">Total Size</label>
        <p className="text-white text-lg">{formatBytes(totalSize)}</p>
      </div>
      
      <div>
        <label className="text-xs text-gray-500 uppercase">File Types</label>
        <div className="flex flex-wrap gap-2 mt-2">
          {extensions.map(ext => (
            <span 
              key={ext}
              className="px-2 py-1 bg-gray-700 text-gray-300 text-xs rounded"
            >
              {ext}
            </span>
          ))}
        </div>
      </div>
      
      <div className="pt-4 border-t border-gray-700">
        <button className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 rounded text-sm">
          Organize Selected
        </button>
      </div>
    </div>
  )
}

/**
 * Helper Functions
 */

function getFileIcon(ext) {
  const iconClass = "text-gray-400"
  switch (ext) {
    case 'cbz':
    case 'cbr':
    case 'cb7':
      return <Archive size={16} className={iconClass} />
    case 'pdf':
      return <File size={16} className={iconClass} />
    default:
      return <File size={16} className={iconClass} />
  }
}

function formatBytes(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
}

function buildFileTree(files) {
  // For now, return flat list
  // TODO: Build hierarchical tree structure
  return files
}
