import React, { useState, useCallback } from 'react'
import { useMutation, useQueryClient } from 'react-query'
import { FileType, Play, RefreshCw, Check, X, ChevronDown, FileArchive, Book, Image, File, ArrowRight, Loader2, FolderOpen, Settings } from 'lucide-react'
import { useCtrlEnter } from '../hooks/useKeyboardShortcuts'
import { ShortcutBadge } from '../components/KeyboardShortcuts'

interface FileItem { path: string; name: string; size: number; extension: string }
interface ConversionJob { id: string; source_file: FileItem; target_format: string; status: 'pending' | 'converting' | 'completed' | 'failed'; progress: number; error?: string }

const FORMATS = {
  comic: [{ value: 'cbz', label: 'CBZ', icon: FileArchive }, { value: 'cbr', label: 'CBR', icon: FileArchive }, { value: 'cb7', label: 'CB7', icon: FileArchive }, { value: 'pdf', label: 'PDF', icon: File }],
  ebook: [{ value: 'epub', label: 'EPUB', icon: Book }, { value: 'mobi', label: 'MOBI', icon: Book }]
}

export default function Converter() {
  const [scanPath, setScanPath] = useState('')
  const [selectedFiles, setSelectedFiles] = useState<FileItem[]>([])
  const [targetFormat, setTargetFormat] = useState('cbz')
  const [outputDir, setOutputDir] = useState('')
  const [preserveOriginal, setPreserveOriginal] = useState(true)
  const [overwriteExisting, setOverwriteExisting] = useState(false)
  const [jobs, setJobs] = useState<ConversionJob[]>([])
  const [showAdvanced, setShowAdvanced] = useState(false)
  const [imageQuality, setImageQuality] = useState(85)
  const [resizePercent, setResizePercent] = useState(100)
  const queryClient = useQueryClient()

  const scanMutation = useMutation(async () => {
    const response = await fetch('http://localhost:8000/api/v1/scan', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ path: scanPath, recursive: true, file_types: ['.cbz', '.cbr', '.cb7', '.pdf', '.epub'] }) })
    if (!response.ok) throw new Error('Scan failed')
    return response.json()
  }, { onSuccess: (data) => setSelectedFiles(data.files || []) })

  const convertMutation = useMutation(async () => {
    const response = await fetch('http://localhost:8000/api/v1/convert', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ files: selectedFiles.map(f => f.path), target_format: targetFormat, output_dir: outputDir || undefined, preserve_original: preserveOriginal, overwrite_existing: overwriteExisting, options: { image_quality: imageQuality, resize_percent: resizePercent } }) })
    if (!response.ok) throw new Error('Conversion failed')
    return response.json()
  }, {
    onSuccess: () => {
      const newJobs: ConversionJob[] = selectedFiles.map((file, i) => ({ id: `job-${Date.now()}-${i}`, source_file: file, target_format: targetFormat, status: 'pending', progress: 0 }))
      setJobs([...jobs, ...newJobs])
      queryClient.invalidateQueries('operations')
    }
  })

  const runConversion = useCallback(() => {
    if (selectedFiles.length > 0 && !convertMutation.isLoading) {
      convertMutation.mutate()
    }
  }, [selectedFiles, convertMutation])

  // Keyboard shortcut: Ctrl+Enter to start conversion
  useCtrlEnter(runConversion)

  const toggleFile = (file: FileItem) => selectedFiles.find(f => f.path === file.path) ? setSelectedFiles(selectedFiles.filter(f => f.path !== file.path)) : setSelectedFiles([...selectedFiles, file])
  const formatSize = (bytes: number) => { if (bytes === 0) return '0 B'; const k = 1024, sizes = ['B', 'KB', 'MB', 'GB']; const i = Math.floor(Math.log(bytes) / Math.log(k)); return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}` }
  const getFormatIcon = (ext: string) => { if (['cbz', 'cbr', 'cb7'].includes(ext)) return FileArchive; if (['epub', 'mobi'].includes(ext)) return Book; if (['jpg', 'png', 'webp'].includes(ext)) return Image; return File }
  const getStatusColor = (status: ConversionJob['status']) => status === 'completed' ? 'text-green-600 bg-green-50 dark:bg-green-900' : status === 'failed' ? 'text-red-600 bg-red-50 dark:bg-red-900' : status === 'converting' ? 'text-blue-600 bg-blue-50 dark:bg-blue-900' : 'text-gray-600 bg-gray-50 dark:bg-gray-700'

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-2"><FileType className="w-8 h-8 text-primary-600" />Format Converter</h1>
        <p className="text-gray-600 dark:text-gray-400 mt-1">Convert comic books and ebooks between formats</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 flex gap-3">
            <div className="flex-1 relative">
              <FolderOpen className="absolute left-3 top-1/2 transform -translate-y-1/2 w-5 h-5 text-gray-400" />
              <input type="text" value={scanPath} onChange={e => setScanPath(e.target.value)} placeholder="Enter directory path..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white" />
            </div>
            <button onClick={() => scanMutation.mutate()} disabled={!scanPath || scanMutation.isLoading}
              className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:bg-gray-300 flex items-center gap-2">
              {scanMutation.isLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}Scan
            </button>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden">
            <div className="p-4 border-b dark:border-gray-700 flex items-center justify-between">
              <h2 className="font-semibold text-gray-900 dark:text-white">Files to Convert {selectedFiles.length > 0 && <span className="ml-2 text-sm font-normal text-gray-500">({selectedFiles.length} selected)</span>}</h2>
              {scanMutation.data?.files?.length > 0 && <button onClick={() => selectedFiles.length === scanMutation.data.files.length ? setSelectedFiles([]) : setSelectedFiles(scanMutation.data.files)} className="text-sm text-primary-600 hover:text-primary-700">{selectedFiles.length === scanMutation.data.files.length ? 'Deselect All' : 'Select All'}</button>}
            </div>
            <div className="max-h-96 overflow-y-auto">
              {scanMutation.isLoading ? <div className="p-8 text-center text-gray-500"><Loader2 className="w-8 h-8 animate-spin mx-auto mb-2" />Scanning...</div> :
               scanMutation.data?.files?.length > 0 ? <div className="divide-y dark:divide-gray-700">{scanMutation.data.files.map((file: FileItem) => {
                 const Icon = getFormatIcon(file.extension?.replace('.', '') || ''); const isSelected = selectedFiles.find(f => f.path === file.path)
                 return (<div key={file.path} onClick={() => toggleFile(file)} className={`flex items-center gap-3 p-3 cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700 ${isSelected ? 'bg-primary-50 dark:bg-primary-900' : ''}`}>
                   <input type="checkbox" checked={!!isSelected} onChange={() => {}} className="rounded" />
                   <Icon className="w-5 h-5 text-gray-400" />
                   <div className="flex-1 min-w-0"><div className="text-sm font-medium text-gray-900 dark:text-white truncate">{file.name}</div><div className="text-xs text-gray-500">{file.extension?.toUpperCase()} • {formatSize(file.size)}</div></div>
                 </div>)
               })}</div> : <div className="p-8 text-center text-gray-500"><FileType className="w-12 h-12 mx-auto mb-2 text-gray-300" /><p>No files found. Enter a path and click Scan.</p></div>}
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4">
            <h2 className="font-semibold text-gray-900 dark:text-white mb-4">Target Format</h2>
            <div className="space-y-4">
              <div><label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Comic Formats</label>
                <div className="grid grid-cols-2 gap-2">{FORMATS.comic.map(f => <button key={f.value} onClick={() => setTargetFormat(f.value)} className={`flex items-center gap-2 p-2 rounded-md border text-sm ${targetFormat === f.value ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 text-primary-700 dark:text-primary-300' : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:text-white'}`}><f.icon className="w-4 h-4" />{f.value.toUpperCase()}</button>)}</div>
              </div>
              <div><label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Ebook Formats</label>
                <div className="grid grid-cols-2 gap-2">{FORMATS.ebook.map(f => <button key={f.value} onClick={() => setTargetFormat(f.value)} className={`flex items-center gap-2 p-2 rounded-md border text-sm ${targetFormat === f.value ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 text-primary-700 dark:text-primary-300' : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:text-white'}`}><f.icon className="w-4 h-4" />{f.value.toUpperCase()}</button>)}</div>
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4">
            <h2 className="font-semibold text-gray-900 dark:text-white mb-4">Options</h2>
            <div className="space-y-4">
              <div><label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Output Directory</label>
                <input type="text" value={outputDir} onChange={e => setOutputDir(e.target.value)} placeholder="Same as source" className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md text-sm dark:bg-gray-700 dark:text-white" /></div>
              <div className="space-y-2">
                <label className="flex items-center gap-2"><input type="checkbox" checked={preserveOriginal} onChange={e => setPreserveOriginal(e.target.checked)} className="rounded" /><span className="text-sm text-gray-700 dark:text-gray-300">Keep originals</span></label>
                <label className="flex items-center gap-2"><input type="checkbox" checked={overwriteExisting} onChange={e => setOverwriteExisting(e.target.checked)} className="rounded" /><span className="text-sm text-gray-700 dark:text-gray-300">Overwrite existing</span></label>
              </div>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm">
            <button onClick={() => setShowAdvanced(!showAdvanced)} className="w-full p-4 flex items-center justify-between text-left">
              <span className="font-semibold text-gray-900 dark:text-white flex items-center gap-2"><Settings className="w-4 h-4" />Advanced</span>
              <ChevronDown className={`w-5 h-5 transition-transform text-gray-500 ${showAdvanced ? 'rotate-180' : ''}`} />
            </button>
            {showAdvanced && <div className="p-4 pt-0 border-t dark:border-gray-700 space-y-4">
              <div><label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Quality: {imageQuality}%</label><input type="range" min="50" max="100" value={imageQuality} onChange={e => setImageQuality(Number(e.target.value))} className="w-full" /></div>
              <div><label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Resize: {resizePercent}%</label><input type="range" min="25" max="100" step="5" value={resizePercent} onChange={e => setResizePercent(Number(e.target.value))} className="w-full" /></div>
            </div>}
          </div>

          <button onClick={runConversion} disabled={selectedFiles.length === 0 || convertMutation.isLoading}
            className="w-full py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:bg-gray-300 flex items-center justify-center gap-2 font-medium"
            title="Start conversion (Ctrl+Enter)">
            {convertMutation.isLoading ? <><Loader2 className="w-5 h-5 animate-spin" />Converting...</> : <><Play className="w-5 h-5" />Convert {selectedFiles.length} File{selectedFiles.length !== 1 ? 's' : ''}<ShortcutBadge keys="Ctrl+↵" className="hidden sm:inline-flex" /></>}
          </button>

          {selectedFiles.length > 0 && <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-4 text-sm">
            <div className="flex items-center gap-2 text-gray-700 dark:text-gray-300"><span className="font-medium">{selectedFiles.length} files</span><ArrowRight className="w-4 h-4" /><span className="font-medium uppercase">{targetFormat}</span></div>
            <div className="text-gray-500 mt-1">Total: {formatSize(selectedFiles.reduce((s, f) => s + f.size, 0))}</div>
          </div>}
        </div>
      </div>

      {jobs.length > 0 && <div className="mt-6 bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden">
        <div className="p-4 border-b dark:border-gray-700"><h2 className="font-semibold text-gray-900 dark:text-white">Conversion History</h2></div>
        <div className="divide-y dark:divide-gray-700 max-h-64 overflow-y-auto">
          {jobs.map(job => <div key={job.id} className="p-4 flex items-center gap-4">
            <div className={`px-2 py-1 rounded text-xs font-medium ${getStatusColor(job.status)}`}>
              {job.status === 'completed' && <Check className="w-3 h-3 inline mr-1" />}{job.status === 'failed' && <X className="w-3 h-3 inline mr-1" />}{job.status === 'converting' && <Loader2 className="w-3 h-3 inline mr-1 animate-spin" />}{job.status.charAt(0).toUpperCase() + job.status.slice(1)}
            </div>
            <div className="flex-1 min-w-0"><div className="text-sm font-medium text-gray-900 dark:text-white truncate">{job.source_file.name}</div><div className="text-xs text-gray-500">→ {job.target_format.toUpperCase()}</div></div>
            {job.status === 'converting' && <div className="w-24 bg-gray-200 dark:bg-gray-600 rounded-full h-2"><div className="bg-primary-600 h-2 rounded-full transition-all" style={{ width: `${job.progress}%` }} /></div>}
            {job.status === 'failed' && job.error && <span className="text-xs text-red-600">{job.error}</span>}
          </div>)}
        </div>
      </div>}
    </div>
  )
}
