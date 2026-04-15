import React, { useState, useCallback, useMemo } from 'react'
import { useMutation, useQuery, useQueryClient } from 'react-query'
import { 
  FolderTree, Play, ChevronRight, ChevronDown, FileText, Layers, Check, X, 
  Edit2, Save, Trash2, Search, Merge, Split, RefreshCw
} from 'lucide-react'
import { useCtrlEnter } from '../hooks/useKeyboardShortcuts'
import { ShortcutBadge } from '../components/KeyboardShortcuts'
import { VirtualList } from '../components/VirtualList'

interface FileItem {
  path: string
  name: string
  size: number
  extension: string
}

interface FileGroup {
  id: string
  name: string
  files: FileItem[]
  confidence: number
  is_series: boolean
  issue_numbers: string[]
  expanded?: boolean
}

export default function Grouper() {
  const [scanPath, setScanPath] = useState('')
  const [groupingMethod, setGroupingMethod] = useState<'simple' | 'union_find' | 'word_based'>('union_find')
  const [threshold, setThreshold] = useState(85)
  const [minGroupSize, setMinGroupSize] = useState(2)
  const [groups, setGroups] = useState<FileGroup[]>([])
  const [ungrouped, setUngrouped] = useState<FileItem[]>([])
  const [selectedGroups, setSelectedGroups] = useState<Set<string>>(new Set())
  const [searchQuery, setSearchQuery] = useState('')
  const [editingGroup, setEditingGroup] = useState<string | null>(null)
  const [editName, setEditName] = useState('')
  
  const queryClient = useQueryClient()

  const groupMutation = useMutation(
    async () => {
      const response = await fetch('http://localhost:8000/api/v1/group', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ path: scanPath, method: groupingMethod, threshold, min_group_size: minGroupSize })
      })
      if (!response.ok) throw new Error('Grouping failed')
      return response.json()
    },
    {
      onSuccess: (data) => {
        setGroups((data.groups || []).map((g: FileGroup) => ({ ...g, expanded: false })))
        setUngrouped(data.ungrouped || [])
        queryClient.invalidateQueries('operations')
      }
    }
  )

  const runGrouping = useCallback(() => {
    if (scanPath && !groupMutation.isLoading) {
      groupMutation.mutate()
    }
  }, [scanPath, groupMutation])

  // Keyboard shortcut: Ctrl+Enter to run grouping
  useCtrlEnter(runGrouping)

  const toggleGroup = (id: string) => setGroups(groups.map(g => g.id === id ? { ...g, expanded: !g.expanded } : g))
  const toggleSelection = (id: string) => {
    const s = new Set(selectedGroups)
    s.has(id) ? s.delete(id) : s.add(id)
    setSelectedGroups(s)
  }

  const mergeGroups = () => {
    if (selectedGroups.size < 2) return
    const toMerge = groups.filter(g => selectedGroups.has(g.id))
    const remaining = groups.filter(g => !selectedGroups.has(g.id))
    const merged: FileGroup = {
      id: `merged-${Date.now()}`, name: toMerge[0].name + ' (Merged)',
      files: toMerge.flatMap(g => g.files), confidence: Math.min(...toMerge.map(g => g.confidence)),
      is_series: toMerge.some(g => g.is_series), issue_numbers: [...new Set(toMerge.flatMap(g => g.issue_numbers))], expanded: true
    }
    setGroups([...remaining, merged])
    setSelectedGroups(new Set())
  }

  const splitGroup = (id: string) => {
    const group = groups.find(g => g.id === id)
    if (!group) return
    setGroups(groups.filter(g => g.id !== id))
    setUngrouped([...ungrouped, ...group.files])
  }

  const formatSize = (bytes: number) => {
    if (bytes === 0) return '0 B'
    const k = 1024, sizes = ['B', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return `${(bytes / Math.pow(k, i)).toFixed(1)} ${sizes[i]}`
  }

  const filteredGroups = useMemo(() => 
    groups.filter(g => g.name.toLowerCase().includes(searchQuery.toLowerCase())),
    [groups, searchQuery]
  )
  const stats = useMemo(() => ({
    totalGroups: groups.length, totalFiles: groups.reduce((s, g) => s + g.files.length, 0),
    totalSize: groups.reduce((s, g) => s + g.files.reduce((a, f) => a + f.size, 0), 0),
    seriesCount: groups.filter(g => g.is_series).length
  }), [groups])

  // Determine if we should use virtual scrolling (for large lists)
  const useVirtualScroll = filteredGroups.length > 50

  return (
    <div className="p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <FolderTree className="w-8 h-8 text-primary-600" />Series Grouper
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-1">Group comic files into series using smart algorithms</p>
      </div>

      <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4 dark:text-white">Grouping Settings</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="lg:col-span-2">
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Directory Path</label>
            <input type="text" value={scanPath} onChange={e => setScanPath(e.target.value)} placeholder="C:\Comics or /home/user/comics"
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Algorithm</label>
            <select value={groupingMethod} onChange={e => setGroupingMethod(e.target.value as any)}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white">
              <option value="simple">Simple (Fast)</option>
              <option value="union_find">Union-Find (Recommended)</option>
              <option value="word_based">Word-Based (Precise)</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Threshold: {threshold}%</label>
            <input type="range" min="50" max="100" value={threshold} onChange={e => setThreshold(Number(e.target.value))} className="w-full" />
          </div>
        </div>
        <div className="mt-4 flex items-center gap-4">
          <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Min group size:</label>
          <input type="number" min="1" max="10" value={minGroupSize} onChange={e => setMinGroupSize(Number(e.target.value))}
            className="w-20 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white" />
          <button onClick={runGrouping} disabled={!scanPath || groupMutation.isLoading}
            className="ml-auto bg-primary-600 text-white px-6 py-2 rounded-md hover:bg-primary-700 disabled:bg-gray-300 flex items-center gap-2"
            title="Start grouping (Ctrl+Enter)">
            {groupMutation.isLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            {groupMutation.isLoading ? 'Grouping...' : 'Start Grouping'}
            <ShortcutBadge keys="Ctrl+↵" className="hidden sm:inline-flex" />
          </button>
        </div>
      </div>

      {groups.length > 0 && (
        <>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 text-center">
              <div className="text-2xl font-bold text-primary-600">{stats.totalGroups}</div>
              <div className="text-sm text-gray-600 dark:text-gray-400">Groups</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 text-center">
              <div className="text-2xl font-bold text-green-600">{stats.totalFiles}</div>
              <div className="text-sm text-gray-600 dark:text-gray-400">Files</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 text-center">
              <div className="text-2xl font-bold text-blue-600">{formatSize(stats.totalSize)}</div>
              <div className="text-sm text-gray-600 dark:text-gray-400">Total Size</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 text-center">
              <div className="text-2xl font-bold text-purple-600">{stats.seriesCount}</div>
              <div className="text-sm text-gray-600 dark:text-gray-400">Series</div>
            </div>
          </div>

          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4 mb-4 flex items-center gap-4 flex-wrap">
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 text-gray-400" />
              <input type="text" value={searchQuery} onChange={e => setSearchQuery(e.target.value)} placeholder="Search groups..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white" />
            </div>
            <button onClick={() => selectedGroups.size === groups.length ? setSelectedGroups(new Set()) : setSelectedGroups(new Set(groups.map(g => g.id)))}
              className="px-3 py-2 bg-gray-100 dark:bg-gray-700 rounded-md hover:bg-gray-200 dark:hover:bg-gray-600 flex items-center gap-2 dark:text-white">
              <Check className="w-4 h-4" />{selectedGroups.size === groups.length ? 'Deselect All' : 'Select All'}
            </button>
            {selectedGroups.size >= 2 && (
              <button onClick={mergeGroups} className="px-3 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 flex items-center gap-2">
                <Merge className="w-4 h-4" />Merge ({selectedGroups.size})
              </button>
            )}
          </div>
        </>
      )}

      <div className="space-y-3">
        {filteredGroups.map(group => (
          <div key={group.id} className={`bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden border-2 transition-colors ${selectedGroups.has(group.id) ? 'border-primary-500' : 'border-transparent'}`}>
            <div className="flex items-center gap-3 p-4 cursor-pointer hover:bg-gray-50 dark:hover:bg-gray-700" onClick={() => toggleGroup(group.id)}>
              <input type="checkbox" checked={selectedGroups.has(group.id)} onChange={e => { e.stopPropagation(); toggleSelection(group.id) }} className="rounded" />
              {group.expanded ? <ChevronDown className="w-5 h-5 text-gray-500" /> : <ChevronRight className="w-5 h-5 text-gray-500" />}
              <Layers className={`w-5 h-5 ${group.is_series ? 'text-purple-500' : 'text-gray-400'}`} />
              {editingGroup === group.id ? (
                <input type="text" value={editName} onChange={e => setEditName(e.target.value)} onClick={e => e.stopPropagation()}
                  onKeyDown={e => { if (e.key === 'Enter') { setGroups(groups.map(g => g.id === group.id ? { ...g, name: editName } : g)); setEditingGroup(null) } }}
                  className="flex-1 px-2 py-1 border border-gray-300 rounded dark:bg-gray-700 dark:text-white" autoFocus />
              ) : <span className="flex-1 font-medium text-gray-900 dark:text-white">{group.name}</span>}
              <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 text-xs rounded-full">{group.files.length} files</span>
              <span className="px-2 py-1 bg-blue-100 dark:bg-blue-900 text-blue-600 dark:text-blue-300 text-xs rounded-full">{formatSize(group.files.reduce((s, f) => s + f.size, 0))}</span>
              <span className={`px-2 py-1 text-xs rounded-full ${group.confidence >= 90 ? 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-300' : group.confidence >= 70 ? 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900 dark:text-yellow-300' : 'bg-red-100 text-red-600 dark:bg-red-900 dark:text-red-300'}`}>{group.confidence}%</span>
              {group.is_series && <span className="px-2 py-1 bg-purple-100 dark:bg-purple-900 text-purple-600 dark:text-purple-300 text-xs rounded-full">Series</span>}
              <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                {editingGroup === group.id ? (
                  <><button onClick={() => { setGroups(groups.map(g => g.id === group.id ? { ...g, name: editName } : g)); setEditingGroup(null) }} className="p-1 text-green-600 hover:bg-green-50 rounded"><Save className="w-4 h-4" /></button>
                  <button onClick={() => setEditingGroup(null)} className="p-1 text-gray-600 hover:bg-gray-50 rounded"><X className="w-4 h-4" /></button></>
                ) : (
                  <><button onClick={() => { setEditingGroup(group.id); setEditName(group.name) }} className="p-1 text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900 rounded" title="Rename"><Edit2 className="w-4 h-4" /></button>
                  <button onClick={() => splitGroup(group.id)} className="p-1 text-orange-600 hover:bg-orange-50 dark:hover:bg-orange-900 rounded" title="Split"><Split className="w-4 h-4" /></button></>
                )}
              </div>
            </div>
            {group.expanded && (
              <div className="border-t bg-gray-50 dark:bg-gray-900 p-4 space-y-2">
                {group.files.map(file => (
                  <div key={file.path} className="flex items-center gap-3 p-2 bg-white dark:bg-gray-800 rounded border dark:border-gray-700">
                    <FileText className="w-4 h-4 text-gray-400" />
                    <span className="flex-1 text-sm text-gray-700 dark:text-gray-300 truncate">{file.name}</span>
                    <span className="text-xs text-gray-500">{formatSize(file.size)}</span>
                    <button onClick={() => { setUngrouped([...ungrouped, file]); setGroups(groups.map(g => g.id === group.id ? { ...g, files: g.files.filter(f => f.path !== file.path) } : g).filter(g => g.files.length > 0)) }}
                      className="p-1 text-red-500 hover:bg-red-50 dark:hover:bg-red-900 rounded" title="Remove"><X className="w-3 h-3" /></button>
                  </div>
                ))}
                {group.issue_numbers.length > 0 && (
                  <div className="mt-4 pt-4 border-t dark:border-gray-700">
                    <span className="text-xs font-medium text-gray-500">Issues: </span>
                    <span className="text-xs text-gray-700 dark:text-gray-300">{group.issue_numbers.join(', ')}</span>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {groups.length === 0 && !groupMutation.isLoading && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-12 text-center">
            <FolderTree className="w-16 h-16 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">No Groups Yet</h3>
            <p className="text-gray-600 dark:text-gray-400">Enter a directory path and click "Start Grouping" to organize your comics.</p>
          </div>
        )}

        {ungrouped.length > 0 && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden mt-6">
            <div className="p-4 bg-yellow-50 dark:bg-yellow-900 border-b border-yellow-100 dark:border-yellow-800">
              <h3 className="font-medium text-yellow-800 dark:text-yellow-200 flex items-center gap-2"><FileText className="w-5 h-5" />Ungrouped ({ungrouped.length})</h3>
            </div>
            {ungrouped.length > 100 ? (
              /* Use virtual scrolling for large lists */
              <VirtualList
                items={ungrouped}
                itemHeight={44}
                className="h-64"
                renderItem={(file, index, style) => (
                  <div key={file.path} style={style} className="px-4">
                    <div className="flex items-center gap-3 p-2 bg-gray-50 dark:bg-gray-700 rounded hover:bg-gray-100 dark:hover:bg-gray-600">
                      <FileText className="w-4 h-4 text-gray-400" />
                      <span className="flex-1 text-sm text-gray-700 dark:text-gray-300 truncate">{file.name}</span>
                      <span className="text-xs text-gray-500">{formatSize(file.size)}</span>
                      <select onChange={e => { if (e.target.value) { setGroups(groups.map(g => g.id === e.target.value ? { ...g, files: [...g.files, file] } : g)); setUngrouped(ungrouped.filter(f => f.path !== file.path)); e.target.value = '' } }}
                        className="text-xs px-2 py-1 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" defaultValue="">
                        <option value="">Add to...</option>
                        {groups.map(g => <option key={g.id} value={g.id}>{g.name}</option>)}
                      </select>
                    </div>
                  </div>
                )}
              />
            ) : (
              <div className="p-4 space-y-2 max-h-64 overflow-y-auto">
                {ungrouped.map(file => (
                  <div key={file.path} className="flex items-center gap-3 p-2 bg-gray-50 dark:bg-gray-700 rounded hover:bg-gray-100 dark:hover:bg-gray-600">
                    <FileText className="w-4 h-4 text-gray-400" />
                    <span className="flex-1 text-sm text-gray-700 dark:text-gray-300 truncate">{file.name}</span>
                    <span className="text-xs text-gray-500">{formatSize(file.size)}</span>
                    <select onChange={e => { if (e.target.value) { setGroups(groups.map(g => g.id === e.target.value ? { ...g, files: [...g.files, file] } : g)); setUngrouped(ungrouped.filter(f => f.path !== file.path)); e.target.value = '' } }}
                      className="text-xs px-2 py-1 border rounded dark:bg-gray-700 dark:border-gray-600 dark:text-white" defaultValue="">
                      <option value="">Add to...</option>
                      {groups.map(g => <option key={g.id} value={g.id}>{g.name}</option>)}
                    </select>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
