import React, { useState, useCallback, useRef } from 'react'
import { Upload, X, File, FileArchive, Book, Image, AlertCircle, Check, Loader2 } from 'lucide-react'

interface FileWithPreview {
  file: File
  id: string
  preview?: string
  error?: string
  uploading?: boolean
  uploaded?: boolean
  progress?: number
}

interface DropZoneProps {
  onFilesSelected: (files: File[]) => void
  accept?: string[]
  maxFiles?: number
  maxSize?: number // in bytes
  multiple?: boolean
  disabled?: boolean
  className?: string
  showPreview?: boolean
}

const SUPPORTED_EXTENSIONS = {
  comic: ['.cbz', '.cbr', '.cb7', '.cbt'],
  ebook: ['.epub', '.mobi', '.pdf'],
  image: ['.jpg', '.jpeg', '.png', '.webp', '.gif']
}

const ALL_EXTENSIONS = [
  ...SUPPORTED_EXTENSIONS.comic,
  ...SUPPORTED_EXTENSIONS.ebook,
  ...SUPPORTED_EXTENSIONS.image
]

export function DropZone({
  onFilesSelected,
  accept = ALL_EXTENSIONS,
  maxFiles = 50,
  maxSize = 100 * 1024 * 1024, // 100MB default
  multiple = true,
  disabled = false,
  className = '',
  showPreview = true
}: DropZoneProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [files, setFiles] = useState<FileWithPreview[]>([])
  const [error, setError] = useState<string | null>(null)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 B'
    const k = 1024
    const sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`
  }

  const getFileIcon = (fileName: string) => {
    const ext = '.' + fileName.split('.').pop()?.toLowerCase()
    if (SUPPORTED_EXTENSIONS.comic.includes(ext)) return FileArchive
    if (SUPPORTED_EXTENSIONS.ebook.includes(ext)) return Book
    if (SUPPORTED_EXTENSIONS.image.includes(ext)) return Image
    return File
  }

  const validateFile = useCallback((file: File): string | null => {
    // Check file extension
    const ext = '.' + file.name.split('.').pop()?.toLowerCase()
    if (!accept.includes(ext)) {
      return `File type ${ext} not supported`
    }

    // Check file size
    if (file.size > maxSize) {
      return `File too large (max ${formatSize(maxSize)})`
    }

    return null
  }, [accept, maxSize])

  const processFiles = useCallback((newFiles: FileList | File[]) => {
    setError(null)
    
    const fileArray = Array.from(newFiles)
    
    // Check max files limit
    if (files.length + fileArray.length > maxFiles) {
      setError(`Maximum ${maxFiles} files allowed`)
      return
    }

    const processedFiles: FileWithPreview[] = fileArray.map(file => {
      const id = `${file.name}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
      const error = validateFile(file)
      
      return {
        file,
        id,
        error: error || undefined,
        preview: file.type.startsWith('image/') ? URL.createObjectURL(file) : undefined
      }
    })

    const validFiles = processedFiles.filter(f => !f.error)
    
    if (validFiles.length > 0) {
      setFiles(prev => [...prev, ...processedFiles])
      onFilesSelected(validFiles.map(f => f.file))
    } else if (processedFiles.length > 0) {
      setError(processedFiles[0].error || 'Invalid files')
    }
  }, [files.length, maxFiles, validateFile, onFilesSelected])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (!disabled) setIsDragging(true)
  }, [disabled])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragging(false)
    
    if (disabled) return
    
    const droppedFiles = e.dataTransfer.files
    if (droppedFiles.length > 0) {
      processFiles(droppedFiles)
    }
  }, [disabled, processFiles])

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = e.target.files
    if (selectedFiles && selectedFiles.length > 0) {
      processFiles(selectedFiles)
    }
    // Reset input so same file can be selected again
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }, [processFiles])

  const removeFile = useCallback((id: string) => {
    setFiles(prev => {
      const file = prev.find(f => f.id === id)
      if (file?.preview) {
        URL.revokeObjectURL(file.preview)
      }
      return prev.filter(f => f.id !== id)
    })
  }, [])

  const clearAll = useCallback(() => {
    files.forEach(f => {
      if (f.preview) URL.revokeObjectURL(f.preview)
    })
    setFiles([])
    setError(null)
  }, [files])

  return (
    <div className={className}>
      {/* Drop Zone */}
      <div
        onClick={() => !disabled && fileInputRef.current?.click()}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`
          relative border-2 border-dashed rounded-lg p-8 text-center transition-all cursor-pointer
          ${isDragging 
            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20' 
            : 'border-gray-300 dark:border-gray-600 hover:border-gray-400 dark:hover:border-gray-500'
          }
          ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple={multiple}
          accept={accept.join(',')}
          onChange={handleFileInput}
          className="hidden"
          disabled={disabled}
        />

        <Upload className={`w-12 h-12 mx-auto mb-4 ${isDragging ? 'text-primary-500' : 'text-gray-400'}`} />
        
        <p className="text-lg font-medium text-gray-700 dark:text-gray-200 mb-1">
          {isDragging ? 'Drop files here' : 'Drag & drop files here'}
        </p>
        <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
          or click to browse
        </p>
        
        <div className="flex flex-wrap justify-center gap-2 text-xs text-gray-400">
          {accept.slice(0, 8).map(ext => (
            <span key={ext} className="px-2 py-1 bg-gray-100 dark:bg-gray-700 rounded">
              {ext.toUpperCase()}
            </span>
          ))}
          {accept.length > 8 && (
            <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 rounded">
              +{accept.length - 8} more
            </span>
          )}
        </div>
        
        <p className="text-xs text-gray-400 mt-4">
          Max {maxFiles} files, up to {formatSize(maxSize)} each
        </p>
      </div>

      {/* Error Message */}
      {error && (
        <div className="mt-4 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg flex items-center gap-2 text-red-600 dark:text-red-400">
          <AlertCircle className="w-5 h-5 flex-shrink-0" />
          <span className="text-sm">{error}</span>
          <button onClick={() => setError(null)} className="ml-auto p-1 hover:bg-red-100 dark:hover:bg-red-900 rounded">
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* File List */}
      {showPreview && files.length > 0 && (
        <div className="mt-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700 dark:text-gray-200">
              {files.length} file{files.length !== 1 ? 's' : ''} selected
            </span>
            <button
              onClick={clearAll}
              className="text-sm text-red-600 hover:text-red-700 dark:text-red-400"
            >
              Clear all
            </button>
          </div>
          
          <div className="space-y-2 max-h-64 overflow-y-auto">
            {files.map(file => {
              const Icon = getFileIcon(file.file.name)
              
              return (
                <div
                  key={file.id}
                  className={`flex items-center gap-3 p-3 rounded-lg border ${
                    file.error 
                      ? 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800' 
                      : file.uploaded
                        ? 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800'
                        : 'bg-white dark:bg-gray-800 border-gray-200 dark:border-gray-700'
                  }`}
                >
                  {/* Preview/Icon */}
                  {file.preview ? (
                    <img src={file.preview} alt="" className="w-10 h-10 object-cover rounded" />
                  ) : (
                    <div className="w-10 h-10 flex items-center justify-center bg-gray-100 dark:bg-gray-700 rounded">
                      <Icon className="w-5 h-5 text-gray-500 dark:text-gray-400" />
                    </div>
                  )}

                  {/* File Info */}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-700 dark:text-gray-200 truncate">
                      {file.file.name}
                    </p>
                    <p className="text-xs text-gray-500">
                      {formatSize(file.file.size)}
                      {file.error && <span className="text-red-500 ml-2">{file.error}</span>}
                    </p>
                  </div>

                  {/* Status/Actions */}
                  <div className="flex items-center gap-2">
                    {file.uploading && <Loader2 className="w-4 h-4 text-primary-500 animate-spin" />}
                    {file.uploaded && <Check className="w-4 h-4 text-green-500" />}
                    {file.error && <AlertCircle className="w-4 h-4 text-red-500" />}
                    
                    <button
                      onClick={() => removeFile(file.id)}
                      className="p-1 text-gray-400 hover:text-red-500 hover:bg-gray-100 dark:hover:bg-gray-700 rounded"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

export default DropZone
