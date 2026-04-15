import React, { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { Cloud as CloudIcon, Plus, Upload, Download, Trash2, FolderPlus, Search, RefreshCw } from 'lucide-react'
import { apiClient } from '../services/api'

interface CloudFile {
  id: string
  name: string
  size: number
  modified: string
  mime_type: string
  path: string
  is_folder: boolean
}

interface Provider {
  name: string
  label: string
  icon: string
}

const PROVIDERS: Provider[] = [
  { name: 'google_drive', label: 'Google Drive', icon: '🔵' },
  { name: 'dropbox', label: 'Dropbox', icon: '🔷' },
  { name: 'onedrive', label: 'OneDrive', icon: '🔶' }
]

export default function Cloud() {
  const [selectedProvider, setSelectedProvider] = useState<string | null>(null)
  const [showAddProvider, setShowAddProvider] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [selectedFiles, setSelectedFiles] = useState<Set<string>>(new Set())
  
  const queryClient = useQueryClient()
  
  // Fetch configured providers
  const { data: providersData } = useQuery(
    'cloud-providers',
    async () => {
      const response = await fetch('http://localhost:8000/api/v1/cloud/providers')
      return response.json()
    }
  )
  
  // Fetch files from selected provider
  const { data: filesData, isLoading: filesLoading, refetch: refetchFiles } = useQuery(
    ['cloud-files', selectedProvider],
    async () => {
      if (!selectedProvider) return null
      const response = await fetch('http://localhost:8000/api/v1/cloud/files/list', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: selectedProvider })
      })
      return response.json()
    },
    { enabled: !!selectedProvider }
  )
  
  const configuredProviders = providersData?.providers || []
  const files: CloudFile[] = filesData?.files || []
  
  // Format file size
  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB', 'TB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`
  }
  
  // Format date
  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString()
  }
  
  // Add provider form
  const AddProviderForm = () => {
    const [provider, setProvider] = useState('google_drive')
    const [accessToken, setAccessToken] = useState('')
    
    const addProviderMutation = useMutation(
      async () => {
        const response = await fetch('http://localhost:8000/api/v1/cloud/providers', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ provider, access_token: accessToken })
        })
        if (!response.ok) throw new Error('Failed to add provider')
        return response.json()
      },
      {
        onSuccess: () => {
          queryClient.invalidateQueries('cloud-providers')
          setShowAddProvider(false)
          setAccessToken('')
        }
      }
    )
    
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
        <div className="bg-white rounded-lg shadow-xl p-6 max-w-md w-full">
          <h2 className="text-2xl font-bold mb-4">Add Cloud Provider</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Provider
              </label>
              <select
                value={provider}
                onChange={(e) => setProvider(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
              >
                {PROVIDERS.map(p => (
                  <option key={p.name} value={p.name}>
                    {p.icon} {p.label}
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Access Token
              </label>
              <input
                type="password"
                value={accessToken}
                onChange={(e) => setAccessToken(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md"
                placeholder="Enter access token"
              />
              <p className="mt-1 text-xs text-gray-500">
                Get your access token from the provider's API console
              </p>
            </div>
            
            <div className="flex gap-2">
              <button
                onClick={() => addProviderMutation.mutate()}
                disabled={!accessToken || addProviderMutation.isLoading}
                className="flex-1 bg-blue-500 text-white px-4 py-2 rounded-md hover:bg-blue-600 disabled:bg-gray-300"
              >
                {addProviderMutation.isLoading ? 'Adding...' : 'Add Provider'}
              </button>
              <button
                onClick={() => setShowAddProvider(false)}
                className="flex-1 bg-gray-200 text-gray-700 px-4 py-2 rounded-md hover:bg-gray-300"
              >
                Cancel
              </button>
            </div>
            
            {addProviderMutation.isError && (
              <p className="text-red-500 text-sm">
                Failed to add provider. Please check your token.
              </p>
            )}
          </div>
        </div>
      </div>
    )
  }
  
  // File actions
  const downloadFileMutation = useMutation(
    async (file: CloudFile) => {
      const response = await fetch('http://localhost:8000/api/v1/cloud/files/download', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider: selectedProvider,
          file_id: file.id,
          local_path: `./downloads/${file.name}`
        })
      })
      if (!response.ok) throw new Error('Download failed')
      return response.json()
    }
  )
  
  const deleteFileMutation = useMutation(
    async (file: CloudFile) => {
      const response = await fetch('http://localhost:8000/api/v1/cloud/files/delete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          provider: selectedProvider,
          file_id: file.id
        })
      })
      if (!response.ok) throw new Error('Delete failed')
      return response.json()
    },
    {
      onSuccess: () => {
        refetchFiles()
      }
    }
  )
  
  const toggleFileSelection = (fileId: string) => {
    const newSelection = new Set(selectedFiles)
    if (newSelection.has(fileId)) {
      newSelection.delete(fileId)
    } else {
      newSelection.add(fileId)
    }
    setSelectedFiles(newSelection)
  }
  
  return (
    <div className="p-6">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 flex items-center gap-2">
            <CloudIcon className="w-8 h-8" />
            Cloud Storage
          </h1>
          <p className="text-gray-600 mt-1">
            Manage your files across Google Drive, Dropbox, and OneDrive
          </p>
        </div>
        
        <button
          onClick={() => setShowAddProvider(true)}
          className="bg-blue-500 text-white px-4 py-2 rounded-md hover:bg-blue-600 flex items-center gap-2"
        >
          <Plus className="w-5 h-5" />
          Add Provider
        </button>
      </div>
      
      {/* Provider tabs */}
      <div className="bg-white rounded-lg shadow-sm mb-6">
        <div className="flex border-b">
          {PROVIDERS.filter(p => configuredProviders.includes(p.name)).map(provider => (
            <button
              key={provider.name}
              onClick={() => setSelectedProvider(provider.name)}
              className={`px-6 py-3 font-medium transition-colors ${
                selectedProvider === provider.name
                  ? 'border-b-2 border-blue-500 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {provider.icon} {provider.label}
            </button>
          ))}
          
          {configuredProviders.length === 0 && (
            <div className="px-6 py-8 text-center w-full text-gray-500">
              No cloud providers configured. Click "Add Provider" to get started.
            </div>
          )}
        </div>
        
        {/* File browser */}
        {selectedProvider && (
          <div className="p-4">
            {/* Toolbar */}
            <div className="flex items-center gap-2 mb-4">
              <div className="flex-1 relative">
                <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search files..."
                  className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-md"
                />
              </div>
              
              <button
                onClick={() => refetchFiles()}
                className="p-2 bg-gray-100 rounded-md hover:bg-gray-200"
                title="Refresh"
              >
                <RefreshCw className="w-5 h-5" />
              </button>
              
              <button
                className="p-2 bg-green-500 text-white rounded-md hover:bg-green-600"
                title="Upload"
              >
                <Upload className="w-5 h-5" />
              </button>
              
              <button
                className="p-2 bg-blue-500 text-white rounded-md hover:bg-blue-600"
                title="Create Folder"
              >
                <FolderPlus className="w-5 h-5" />
              </button>
              
              {selectedFiles.size > 0 && (
                <button
                  className="p-2 bg-red-500 text-white rounded-md hover:bg-red-600"
                  title="Delete Selected"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
              )}
            </div>
            
            {/* File list */}
            {filesLoading ? (
              <div className="text-center py-8 text-gray-500">Loading files...</div>
            ) : files.length === 0 ? (
              <div className="text-center py-8 text-gray-500">No files found</div>
            ) : (
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="w-8 px-3 py-3"></th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Name</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Size</th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Modified</th>
                      <th className="px-6 py-3 text-right text-xs font-medium text-gray-500 uppercase">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {files
                      .filter(f => f.name.toLowerCase().includes(searchQuery.toLowerCase()))
                      .map(file => (
                        <tr key={file.id} className="hover:bg-gray-50">
                          <td className="px-3 py-4">
                            <input
                              type="checkbox"
                              checked={selectedFiles.has(file.id)}
                              onChange={() => toggleFileSelection(file.id)}
                              className="rounded"
                            />
                          </td>
                          <td className="px-6 py-4">
                            <div className="flex items-center gap-2">
                              <span className="text-xl">
                                {file.is_folder ? '📁' : '📄'}
                              </span>
                              <span className="font-medium text-gray-900">{file.name}</span>
                            </div>
                          </td>
                          <td className="px-6 py-4 text-sm text-gray-600">
                            {formatSize(file.size)}
                          </td>
                          <td className="px-6 py-4 text-sm text-gray-600">
                            {formatDate(file.modified)}
                          </td>
                          <td className="px-6 py-4 text-right">
                            <div className="flex items-center justify-end gap-2">
                              <button
                                onClick={() => downloadFileMutation.mutate(file)}
                                disabled={file.is_folder}
                                className="p-1 text-blue-600 hover:bg-blue-50 rounded disabled:opacity-50"
                                title="Download"
                              >
                                <Download className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() => {
                                  if (confirm(`Delete ${file.name}?`)) {
                                    deleteFileMutation.mutate(file)
                                  }
                                }}
                                className="p-1 text-red-600 hover:bg-red-50 rounded"
                                title="Delete"
                              >
                                <Trash2 className="w-4 h-4" />
                              </button>
                            </div>
                          </td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
      
      {/* Selected files info */}
      {selectedFiles.size > 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-blue-800">
            {selectedFiles.size} file{selectedFiles.size > 1 ? 's' : ''} selected
          </p>
        </div>
      )}
      
      {/* Add provider modal */}
      {showAddProvider && <AddProviderForm />}
    </div>
  )
}
