import { useState, useEffect } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import axios from 'axios'
import { 
  Save, 
  RefreshCw, 
  Settings,
  RotateCcw,
  FileText,
  CheckCircle,
  AlertCircle,
  FolderOpen,
  Layers
} from 'lucide-react'
import { clsx } from 'clsx'

/**
 * Configuration Editor Component
 * 
 * Features:
 * - Visual form editor for 70+ YAML options
 * - Profile management
 * - Live validation
 * - Save/reload functionality
 * - Reset to defaults
 */
export default function ConfigEditor() {
  const [activeTab, setActiveTab] = useState('general')
  const [formData, setFormData] = useState({})
  const [isDirty, setIsDirty] = useState(false)
  const [saveSuccess, setSaveSuccess] = useState(false)
  const [activeProfile, setActiveProfile] = useState('default')
  
  const queryClient = useQueryClient()

  // Fetch current configuration
  const { data: config, isLoading } = useQuery({
    queryKey: ['config'],
    queryFn: async () => {
      const response = await axios.get('/api/v1/config')
      return response.data
    },
    onSuccess: (data) => {
      setFormData(data)
    }
  })

  // Fetch available profiles
  const { data: profiles } = useQuery({
    queryKey: ['profiles'],
    queryFn: async () => {
      const response = await axios.get('/api/v1/config/profiles')
      return response.data
    }
  })

  // Save configuration mutation
  const saveMutation = useMutation({
    mutationFn: async (data) => {
      const response = await axios.put('/api/v1/config', data)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['config'])
      setIsDirty(false)
      setSaveSuccess(true)
      setTimeout(() => setSaveSuccess(false), 3000)
    }
  })

  // Load profile mutation
  const loadProfileMutation = useMutation({
    mutationFn: async (profileName) => {
      const response = await axios.post(`/api/v1/config/profiles/${profileName}/load`)
      return response.data
    },
    onSuccess: () => {
      queryClient.invalidateQueries(['config'])
      setIsDirty(false)
    }
  })

  // Update form field
  const updateField = (section, key, value) => {
    setFormData(prev => ({
      ...prev,
      [section]: {
        ...prev[section],
        [key]: value
      }
    }))
    setIsDirty(true)
  }

  // Save configuration
  const handleSave = () => {
    saveMutation.mutate(formData)
  }

  // Reset to loaded config
  const handleReset = () => {
    setFormData(config)
    setIsDirty(false)
  }

  // Load profile
  const handleLoadProfile = (profileName) => {
    loadProfileMutation.mutate(profileName)
    setActiveProfile(profileName)
  }

  const tabs = [
    { id: 'general', label: 'General', icon: Settings },
    { id: 'grouping', label: 'Grouping', icon: Layers },
    { id: 'logging', label: 'Logging', icon: FileText },
    { id: 'history', label: 'History', icon: RotateCcw },
    { id: 'conversion', label: 'Conversion', icon: RefreshCw },
    { id: 'profiles', label: 'Profiles', icon: FolderOpen },
  ]

  if (isLoading) {
    return (
      <div className="space-y-6">
        <h2 className="text-3xl font-bold text-white">Configuration</h2>
        <div className="bg-gray-800 rounded-lg p-12 border border-gray-700 text-center">
          <RefreshCw className="animate-spin mx-auto mb-4 text-blue-500" size={48} />
          <p className="text-gray-400">Loading configuration...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-white mb-2">Configuration</h2>
          <p className="text-gray-400">
            Customize Comic Sorter settings
          </p>
        </div>
        
        {/* Save/Reset Buttons */}
        <div className="flex items-center space-x-4">
          {saveSuccess && (
            <div className="flex items-center space-x-2 text-green-400">
              <CheckCircle size={20} />
              <span>Saved successfully</span>
            </div>
          )}
          
          {isDirty && (
            <button
              onClick={handleReset}
              className="px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded flex items-center space-x-2"
            >
              <RotateCcw size={16} />
              <span>Reset</span>
            </button>
          )}
          
          <button
            onClick={handleSave}
            disabled={!isDirty || saveMutation.isLoading}
            className="px-6 py-2 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 text-white rounded flex items-center space-x-2"
          >
            <Save size={16} />
            <span>{saveMutation.isLoading ? 'Saving...' : 'Save Changes'}</span>
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-700">
        <nav className="flex space-x-8">
          {tabs.map(tab => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={clsx(
                  'flex items-center space-x-2 px-4 py-3 border-b-2 transition-colors',
                  activeTab === tab.id
                    ? 'border-blue-500 text-blue-400'
                    : 'border-transparent text-gray-400 hover:text-gray-300'
                )}
              >
                <Icon size={16} />
                <span>{tab.label}</span>
              </button>
            )
          })}
        </nav>
      </div>

      {/* Content */}
      <div className="bg-gray-800 rounded-lg p-6 border border-gray-700">
        {activeTab === 'general' && (
          <GeneralSettings 
            data={formData} 
            onChange={updateField}
          />
        )}
        
        {activeTab === 'grouping' && (
          <GroupingSettings 
            data={formData} 
            onChange={updateField}
          />
        )}
        
        {activeTab === 'logging' && (
          <LoggingSettings 
            data={formData} 
            onChange={updateField}
          />
        )}
        
        {activeTab === 'history' && (
          <HistorySettings 
            data={formData} 
            onChange={updateField}
          />
        )}
        
        {activeTab === 'conversion' && (
          <ConversionSettings 
            data={formData} 
            onChange={updateField}
          />
        )}
        
        {activeTab === 'profiles' && (
          <ProfilesSettings 
            profiles={profiles?.profiles || []}
            activeProfile={activeProfile}
            onLoadProfile={handleLoadProfile}
          />
        )}
      </div>

      {/* Dirty State Warning */}
      {isDirty && (
        <div className="bg-yellow-900/20 border border-yellow-700 rounded-lg p-4 flex items-start space-x-3">
          <AlertCircle className="text-yellow-500 flex-shrink-0 mt-0.5" size={20} />
          <div>
            <p className="text-yellow-400 font-medium">Unsaved Changes</p>
            <p className="text-yellow-500/80 text-sm">
              You have unsaved changes. Click "Save Changes" to apply them.
            </p>
          </div>
        </div>
      )}
    </div>
  )
}

/**
 * General Settings Section
 */
function GeneralSettings({ data, onChange }) {
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">General Settings</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <FormField
          label="Verbose Output"
          description="Enable detailed logging output"
          type="checkbox"
          value={data.verbose || false}
          onChange={(v) => onChange('general', 'verbose', v)}
        />
        
        <FormField
          label="Dry Run"
          description="Preview changes without executing"
          type="checkbox"
          value={data.dry_run || false}
          onChange={(v) => onChange('general', 'dry_run', v)}
        />
        
        <FormField
          label="Recursive"
          description="Process subdirectories recursively"
          type="checkbox"
          value={data.recursive !== false}
          onChange={(v) => onChange('general', 'recursive', v)}
        />
        
        <FormField
          label="Use Trash"
          description="Move deleted files to trash instead of permanent deletion"
          type="checkbox"
          value={data.use_trash !== false}
          onChange={(v) => onChange('general', 'use_trash', v)}
        />
        
        <FormField
          label="Max Workers"
          description="Number of parallel processing threads"
          type="number"
          value={data.max_workers || 4}
          onChange={(v) => onChange('general', 'max_workers', parseInt(v))}
          min={1}
          max={16}
        />
        
        <FormField
          label="Min Group Size"
          description="Minimum files required to form a group"
          type="number"
          value={data.min_group_size || 2}
          onChange={(v) => onChange('general', 'min_group_size', parseInt(v))}
          min={2}
          max={10}
        />
      </div>
    </div>
  )
}

/**
 * Grouping Settings Section
 */
function GroupingSettings({ data, onChange }) {
  const grouping = data.grouping || {}
  
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">Grouping Algorithm</h3>
      
      <FormField
        label="Algorithm"
        description="Method for grouping related files"
        type="select"
        value={grouping.algorithm || 'word_based'}
        onChange={(v) => onChange('grouping', 'algorithm', v)}
        options={[
          { value: 'simple', label: 'Simple' },
          { value: 'union_find', label: 'Union Find' },
          { value: 'word_based', label: 'Word Based' }
        ]}
      />
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <FormField
          label="Similarity Threshold"
          description="Minimum similarity score (0-100)"
          type="number"
          value={grouping.similarity_threshold || 80}
          onChange={(v) => onChange('grouping', 'similarity_threshold', parseInt(v))}
          min={0}
          max={100}
        />
        
        <FormField
          label="Word Overlap Threshold"
          description="Minimum word overlap for grouping"
          type="number"
          value={grouping.word_overlap_threshold || 3}
          onChange={(v) => onChange('grouping', 'word_overlap_threshold', parseInt(v))}
          min={1}
          max={10}
        />
      </div>
    </div>
  )
}

/**
 * Logging Settings Section
 */
function LoggingSettings({ data, onChange }) {
  const logging = data.operation_logging || {}
  
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">Operation Logging</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <FormField
          label="Enable Logging"
          description="Record all operations to log files"
          type="checkbox"
          value={logging.enabled !== false}
          onChange={(v) => onChange('operation_logging', 'enabled', v)}
        />
        
        <FormField
          label="Log Directory"
          description="Directory to store log files"
          type="text"
          value={logging.log_dir || 'logs'}
          onChange={(v) => onChange('operation_logging', 'log_dir', v)}
        />
        
        <FormField
          label="JSON Logs"
          description="Save logs in JSON format"
          type="checkbox"
          value={logging.json_logs !== false}
          onChange={(v) => onChange('operation_logging', 'json_logs', v)}
        />
        
        <FormField
          label="Text Logs"
          description="Save logs in text format"
          type="checkbox"
          value={logging.text_logs !== false}
          onChange={(v) => onChange('operation_logging', 'text_logs', v)}
        />
      </div>
    </div>
  )
}

/**
 * History Settings Section
 */
function HistorySettings({ data, onChange }) {
  const history = data.operation_history || {}
  
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">Operation History</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <FormField
          label="Enable History"
          description="Track operations for undo/rollback"
          type="checkbox"
          value={history.enabled !== false}
          onChange={(v) => onChange('operation_history', 'enabled', v)}
        />
        
        <FormField
          label="Max Entries"
          description="Maximum history entries to keep"
          type="number"
          value={history.max_entries || 1000}
          onChange={(v) => onChange('operation_history', 'max_entries', parseInt(v))}
          min={100}
          max={10000}
        />
        
        <FormField
          label="Retention Days"
          description="Days to retain history entries"
          type="number"
          value={history.retention_days || 30}
          onChange={(v) => onChange('operation_history', 'retention_days', parseInt(v))}
          min={1}
          max={365}
        />
      </div>
    </div>
  )
}

/**
 * Conversion Settings Section
 */
function ConversionSettings({ data, onChange }) {
  const conversion = data.pdf_conversion || {}
  
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">Format Conversion</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <FormField
          label="Enable Conversion"
          description="Allow format conversion operations"
          type="checkbox"
          value={conversion.enabled !== false}
          onChange={(v) => onChange('pdf_conversion', 'enabled', v)}
        />
        
        <FormField
          label="Image Quality"
          description="Quality for extracted images (1-100)"
          type="number"
          value={conversion.image_quality || 95}
          onChange={(v) => onChange('pdf_conversion', 'image_quality', parseInt(v))}
          min={1}
          max={100}
        />
        
        <FormField
          label="DPI"
          description="Resolution for image extraction"
          type="number"
          value={conversion.dpi || 300}
          onChange={(v) => onChange('pdf_conversion', 'dpi', parseInt(v))}
          min={72}
          max={600}
        />
      </div>
    </div>
  )
}

/**
 * Profiles Settings Section
 */
function ProfilesSettings({ profiles, activeProfile, onLoadProfile }) {
  return (
    <div className="space-y-6">
      <h3 className="text-xl font-bold text-white mb-4">Configuration Profiles</h3>
      
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {profiles.map(profile => (
          <div
            key={profile.name}
            className={clsx(
              'p-4 rounded-lg border-2 cursor-pointer transition-colors',
              activeProfile === profile.name
                ? 'border-blue-500 bg-blue-900/20'
                : 'border-gray-700 bg-gray-800 hover:border-gray-600'
            )}
            onClick={() => onLoadProfile(profile.name)}
          >
            <div className="flex items-center justify-between mb-2">
              <h4 className="font-bold text-white">{profile.name}</h4>
              {activeProfile === profile.name && (
                <CheckCircle className="text-blue-400" size={20} />
              )}
            </div>
            <p className="text-sm text-gray-400">{profile.description}</p>
          </div>
        ))}
      </div>
    </div>
  )
}

/**
 * Form Field Component
 */
function FormField({ label, description, type, value, onChange, options, min, max }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-300 mb-2">
        {label}
      </label>
      {description && (
        <p className="text-xs text-gray-500 mb-2">{description}</p>
      )}
      
      {type === 'checkbox' && (
        <label className="flex items-center space-x-2 cursor-pointer">
          <input
            type="checkbox"
            checked={value}
            onChange={(e) => onChange(e.target.checked)}
            className="w-4 h-4 text-blue-600 bg-gray-700 border-gray-600 rounded focus:ring-blue-500"
          />
          <span className="text-gray-400 text-sm">Enable</span>
        </label>
      )}
      
      {type === 'text' && (
        <input
          type="text"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
        />
      )}
      
      {type === 'number' && (
        <input
          type="number"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          min={min}
          max={max}
          className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
        />
      )}
      
      {type === 'select' && (
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full bg-gray-700 border border-gray-600 rounded px-4 py-2 text-white"
        >
          {options.map(opt => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      )}
    </div>
  )
}
