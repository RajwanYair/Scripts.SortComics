import { useState, useEffect } from 'react'
import { useMutation, useQuery } from 'react-query'
import { Settings, Save, RotateCcw, AlertCircle, CheckCircle, FileText, Eye } from 'lucide-react'
import axios from 'axios'
import { PWAStatus } from '../components/PWA'

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

interface ConfigData {
  [key: string]: any
}

interface ConfigSection {
  name: string
  label: string
  icon: any
}

const sections: ConfigSection[] = [
  { name: 'operation', label: 'Operation Settings', icon: Settings },
  { name: 'files', label: 'File Types', icon: FileText },
  { name: 'normalization', label: 'Normalization', icon: FileText },
  { name: 'duplicates', label: 'Duplicates', icon: FileText },
  { name: 'format_conversion', label: 'Format Conversion', icon: FileText },
  { name: 'metadata', label: 'Metadata', icon: FileText },
  { name: 'advanced', label: 'Advanced', icon: Settings },
  { name: 'performance', label: 'Performance', icon: Settings },
  { name: 'logging', label: 'Logging', icon: FileText },
]

export default function Config() {
  const [activeSection, setActiveSection] = useState('operation')
  const [configData, setConfigData] = useState<ConfigData>({})
  const [hasChanges, setHasChanges] = useState(false)
  const [showPreview, setShowPreview] = useState(false)

  // Load config
  const { data: configResponse, isLoading, refetch } = useQuery(
    'config',
    async () => {
      const response = await axios.get(`${API_BASE}/config`)
      return response.data
    }
  )

  useEffect(() => {
    if (configResponse?.config) {
      setConfigData(configResponse.config)
    }
  }, [configResponse])

  // Save config
  const saveMutation = useMutation(
    async (config: ConfigData) => {
      const response = await axios.post(`${API_BASE}/config`, { config })
      return response.data
    },
    {
      onSuccess: () => {
        setHasChanges(false)
        refetch()
      }
    }
  )

  // Validate config
  const validateMutation = useMutation(
    async (config: ConfigData) => {
      const response = await axios.post(`${API_BASE}/config/validate`, { config })
      return response.data
    }
  )

  const handleChange = (section: string, key: string, value: any) => {
    setConfigData((prev) => ({
      ...prev,
      [section]: {
        ...prev[section],
        [key]: value,
      },
    }))
    setHasChanges(true)
  }

  const handleSave = async () => {
    // Validate first
    const validation = await validateMutation.mutateAsync(configData)
    
    if (validation.valid) {
      await saveMutation.mutateAsync(configData)
    }
  }

  const handleReset = () => {
    if (configResponse?.config) {
      setConfigData(configResponse.config)
      setHasChanges(false)
    }
  }

  const renderField = (section: string, key: string, value: any) => {
    const handleFieldChange = (newValue: any) => handleChange(section, key, newValue)

    // Boolean fields
    if (typeof value === 'boolean') {
      return (
        <label className="flex items-center space-x-2 cursor-pointer">
          <input
            type="checkbox"
            checked={value}
            onChange={(e) => handleFieldChange(e.target.checked)}
            className="w-4 h-4 text-primary-600 border-gray-300 rounded focus:ring-primary-500"
          />
          <span className="text-sm text-gray-700">{key.replace(/_/g, ' ')}</span>
        </label>
      )
    }

    // Number fields
    if (typeof value === 'number') {
      return (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {key.replace(/_/g, ' ')}
          </label>
          <input
            type="number"
            value={value}
            onChange={(e) => handleFieldChange(parseFloat(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>
      )
    }

    // String fields
    if (typeof value === 'string') {
      // Select fields for known enums
      if (key === 'mode') {
        return (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Operation Mode
            </label>
            <select
              value={value}
              onChange={(e) => handleFieldChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            >
              <option value="move">Move</option>
              <option value="copy">Copy</option>
              <option value="rename">Rename</option>
              <option value="decrypt">Decrypt</option>
              <option value="convert">Convert</option>
            </select>
          </div>
        )
      }

      if (key === 'grouping_method') {
        return (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Grouping Method
            </label>
            <select
              value={value}
              onChange={(e) => handleFieldChange(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            >
              <option value="simple">Simple</option>
              <option value="union_find">Union Find</option>
              <option value="word_based">Word Based</option>
            </select>
          </div>
        )
      }

      return (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {key.replace(/_/g, ' ')}
          </label>
          <input
            type="text"
            value={value}
            onChange={(e) => handleFieldChange(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>
      )
    }

    // Array fields
    if (Array.isArray(value)) {
      return (
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            {key.replace(/_/g, ' ')}
          </label>
          <div className="space-y-2">
            {value.map((item, index) => (
              <div key={index} className="flex items-center space-x-2">
                <input
                  type="text"
                  value={item}
                  onChange={(e) => {
                    const newArray = [...value]
                    newArray[index] = e.target.value
                    handleFieldChange(newArray)
                  }}
                  className="flex-1 px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                />
                <button
                  onClick={() => {
                    const newArray = value.filter((_, i) => i !== index)
                    handleFieldChange(newArray)
                  }}
                  className="px-3 py-2 text-red-600 hover:bg-red-50 rounded-lg"
                >
                  Remove
                </button>
              </div>
            ))}
            <button
              onClick={() => handleFieldChange([...value, ''])}
              className="px-3 py-2 text-sm text-primary-600 hover:bg-primary-50 rounded-lg"
            >
              + Add Item
            </button>
          </div>
        </div>
      )
    }

    // Object fields (nested) - skip for now, too complex
    if (typeof value === 'object' && value !== null) {
      return (
        <div className="text-sm text-gray-500 italic">
          {key.replace(/_/g, ' ')} (object - use YAML preview to edit)
        </div>
      )
    }

    return null
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading configuration...</div>
      </div>
    )
  }

  const currentSection = configData[activeSection] || {}

  return (
    <div className="flex h-[calc(100vh-12rem)]">
      {/* Sidebar */}
      <div className="w-64 bg-white shadow-lg overflow-y-auto">
        <div className="p-4 border-b">
          <h3 className="font-semibold text-gray-900">Configuration</h3>
        </div>
        <nav className="p-2">
          {sections.map((section) => {
            const Icon = section.icon
            return (
              <button
                key={section.name}
                onClick={() => setActiveSection(section.name)}
                className={`w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left transition-colors ${
                  activeSection === section.name
                    ? 'bg-primary-100 text-primary-600'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                <Icon className="w-5 h-5" />
                <span className="text-sm font-medium">{section.label}</span>
              </button>
            )
          })}
        </nav>
      </div>

      {/* Main content */}
      <div className="flex-1 overflow-y-auto bg-gray-50 p-8">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-3">
                <Settings className="w-6 h-6 text-primary-600" />
                <h2 className="text-2xl font-bold text-gray-900">
                  {sections.find((s) => s.name === activeSection)?.label}
                </h2>
              </div>
              <div className="flex items-center space-x-3">
                <button
                  onClick={() => setShowPreview(!showPreview)}
                  className="flex items-center space-x-2 px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg"
                >
                  <Eye className="w-4 h-4" />
                  <span>{showPreview ? 'Hide' : 'Show'} Preview</span>
                </button>
                <button
                  onClick={handleReset}
                  disabled={!hasChanges}
                  className="flex items-center space-x-2 px-4 py-2 text-gray-700 hover:bg-gray-100 rounded-lg disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <RotateCcw className="w-4 h-4" />
                  <span>Reset</span>
                </button>
                <button
                  onClick={handleSave}
                  disabled={!hasChanges || saveMutation.isLoading}
                  className="flex items-center space-x-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
                >
                  <Save className="w-4 h-4" />
                  <span>{saveMutation.isLoading ? 'Saving...' : 'Save Changes'}</span>
                </button>
              </div>
            </div>

            {hasChanges && (
              <div className="flex items-center space-x-2 text-sm text-yellow-700 bg-yellow-50 px-3 py-2 rounded">
                <AlertCircle className="w-4 h-4" />
                <span>You have unsaved changes</span>
              </div>
            )}

            {saveMutation.isSuccess && (
              <div className="flex items-center space-x-2 text-sm text-green-700 bg-green-50 px-3 py-2 rounded mt-2">
                <CheckCircle className="w-4 h-4" />
                <span>Configuration saved successfully</span>
              </div>
            )}

            {saveMutation.isError && (
              <div className="flex items-center space-x-2 text-sm text-red-700 bg-red-50 px-3 py-2 rounded mt-2">
                <AlertCircle className="w-4 h-4" />
                <span>Failed to save configuration</span>
              </div>
            )}

            {validateMutation.data && !validateMutation.data.valid && (
              <div className="mt-3 p-3 bg-red-50 border border-red-200 rounded">
                <div className="font-medium text-red-900 mb-2">Validation Errors:</div>
                <ul className="list-disc list-inside text-sm text-red-800 space-y-1">
                  {validateMutation.data.errors.map((error: string, index: number) => (
                    <li key={index}>{error}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Form fields */}
          <div className="bg-white rounded-lg shadow-lg p-6 space-y-6">
            {Object.entries(currentSection).map(([key, value]) => (
              <div key={key}>
                {renderField(activeSection, key, value)}
              </div>
            ))}
          </div>

          {/* Preview */}
          {showPreview && (
            <div className="mt-6 bg-white rounded-lg shadow-lg p-6">
              <h3 className="font-semibold text-gray-900 mb-4">YAML Preview</h3>
              <pre className="bg-gray-900 text-gray-100 p-4 rounded-lg overflow-x-auto text-sm font-mono">
                {JSON.stringify(configData, null, 2)}
              </pre>
            </div>
          )}

          {/* PWA Status */}
          <div className="mt-6">
            <PWAStatus />
          </div>
        </div>
      </div>
    </div>
  )
}
