import React, { useState, useEffect, useCallback } from 'react'
import { useMutation, useQuery } from 'react-query'
import { 
  Wand2, Play, Plus, Trash2, Copy, Check, ChevronDown, ChevronRight, 
  ArrowRight, RefreshCw, FileText, FolderOpen, Settings, Info, AlertCircle
} from 'lucide-react'
import { useToast } from '../components/Toast'
import { useCtrlEnter, useCtrlS } from '../hooks/useKeyboardShortcuts'
import { ShortcutBadge } from '../components/KeyboardShortcuts'

interface NormalizerConfig {
  remove_leading_numbers: boolean
  move_numbers_to_end: boolean
  replace_special_chars: boolean
  collapse_underscores: boolean
  remove_single_letter_prefix: boolean
  pad_numbers: boolean
  number_padding_width: number
  unwanted_prefixes: string[]
  unwanted_postfixes: string[]
  lowercase: boolean
  remove_brackets: boolean
}

interface NormalizeStep {
  step: string
  before: string
  after: string
}

interface NormalizeResult {
  original: string
  normalized: string
  steps: NormalizeStep[]
}

const DEFAULT_CONFIG: NormalizerConfig = {
  remove_leading_numbers: true,
  move_numbers_to_end: true,
  replace_special_chars: true,
  collapse_underscores: true,
  remove_single_letter_prefix: true,
  pad_numbers: true,
  number_padding_width: 3,
  unwanted_prefixes: ['chapter_'],
  unwanted_postfixes: ['_epub', '_pdf', '_cbr', '_cbz', '_zip', '_rar'],
  lowercase: false,
  remove_brackets: true
}

const EXAMPLE_FILENAMES = [
  'Batman #5.cbz',
  '001_Spider-Man_Vol_2_#15.cbr',
  'X-Men [2019] (Digital) #42.cbz',
  'a_The_Avengers_Annual_2020.pdf',
  'chapter_Superman_001_epub.epub',
  'The Flash (2016) - 023 (Digital).cbr',
  'Green Lantern Corps v2 #24 (2008).cbz'
]

export default function Normalizer() {
  const { success, error: showError } = useToast()
  const [config, setConfig] = useState<NormalizerConfig>(DEFAULT_CONFIG)
  const [testInput, setTestInput] = useState('')
  const [testInputs, setTestInputs] = useState<string[]>([])
  const [results, setResults] = useState<NormalizeResult[]>([])
  const [expandedResults, setExpandedResults] = useState<Set<number>>(new Set())
  const [showConfig, setShowConfig] = useState(true)
  const [newPrefix, setNewPrefix] = useState('')
  const [newPostfix, setNewPostfix] = useState('')
  const [copied, setCopied] = useState<number | null>(null)

  // Fetch default config from backend
  const { data: serverConfig } = useQuery('normalizer-config', async () => {
    const response = await fetch('http://localhost:8000/api/v1/normalizer/config')
    if (response.ok) return response.json()
    return null
  }, { onSuccess: (data) => data && setConfig(data) })

  // Test normalization mutation
  const testMutation = useMutation(
    async (texts: string[]) => {
      const response = await fetch('http://localhost:8000/api/v1/normalizer/batch', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ texts, config })
      })
      if (!response.ok) throw new Error('Normalization failed')
      return response.json()
    },
    {
      onSuccess: (data) => {
        setResults(data.results)
        if (data.results.length === 1) {
          setExpandedResults(new Set([0]))
        }
      },
      onError: () => showError('Failed to test normalization')
    }
  )

  // Run test
  const runTest = useCallback(() => {
    const inputs = testInput.trim() 
      ? [testInput.trim(), ...testInputs.filter(t => t !== testInput.trim())]
      : testInputs
    
    if (inputs.length === 0) {
      showError('Enter at least one filename to test')
      return
    }
    testMutation.mutate(inputs)
  }, [testInput, testInputs, testMutation, showError])

  // Keyboard shortcut: Ctrl+Enter to run test
  useCtrlEnter(runTest)
  
  // Keyboard shortcut: Ctrl+S to save config (placeholder for future)
  useCtrlS(() => {
    success('Configuration saved locally')
  })

  // Add example to inputs
  const addExample = (example: string) => {
    if (!testInputs.includes(example)) {
      setTestInputs([...testInputs, example])
    }
  }

  // Add all examples
  const addAllExamples = () => {
    setTestInputs([...new Set([...testInputs, ...EXAMPLE_FILENAMES])])
  }

  // Remove from inputs
  const removeInput = (index: number) => {
    setTestInputs(testInputs.filter((_, i) => i !== index))
  }

  // Copy result
  const copyResult = async (index: number, text: string) => {
    await navigator.clipboard.writeText(text)
    setCopied(index)
    setTimeout(() => setCopied(null), 2000)
    success('Copied to clipboard')
  }

  // Toggle result expansion
  const toggleExpand = (index: number) => {
    const newSet = new Set(expandedResults)
    if (newSet.has(index)) {
      newSet.delete(index)
    } else {
      newSet.add(index)
    }
    setExpandedResults(newSet)
  }

  // Config update helpers
  const updateConfig = <K extends keyof NormalizerConfig>(key: K, value: NormalizerConfig[K]) => {
    setConfig(prev => ({ ...prev, [key]: value }))
  }

  const addPrefix = () => {
    if (newPrefix && !config.unwanted_prefixes.includes(newPrefix)) {
      updateConfig('unwanted_prefixes', [...config.unwanted_prefixes, newPrefix])
      setNewPrefix('')
    }
  }

  const removePrefix = (prefix: string) => {
    updateConfig('unwanted_prefixes', config.unwanted_prefixes.filter(p => p !== prefix))
  }

  const addPostfix = () => {
    if (newPostfix && !config.unwanted_postfixes.includes(newPostfix)) {
      updateConfig('unwanted_postfixes', [...config.unwanted_postfixes, newPostfix])
      setNewPostfix('')
    }
  }

  const removePostfix = (postfix: string) => {
    updateConfig('unwanted_postfixes', config.unwanted_postfixes.filter(p => p !== postfix))
  }

  const resetConfig = () => {
    setConfig(DEFAULT_CONFIG)
    success('Configuration reset to defaults')
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Header */}
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white flex items-center gap-2">
          <Wand2 className="w-8 h-8 text-primary-600" />
          Filename Normalizer
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mt-1">
          Test and configure filename normalization settings interactively
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Panel: Input & Results */}
        <div className="lg:col-span-2 space-y-4">
          {/* Test Input */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-4">
            <h2 className="font-semibold text-gray-900 dark:text-white mb-3 flex items-center gap-2">
              <FileText className="w-5 h-5 text-primary-600" />
              Test Input
            </h2>
            
            <div className="flex gap-2 mb-3">
              <input
                type="text"
                value={testInput}
                onChange={e => setTestInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && runTest()}
                placeholder="Enter filename or directory name to test..."
                className="flex-1 px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md dark:bg-gray-700 dark:text-white"
              />
              <button
                onClick={runTest}
                disabled={testMutation.isLoading}
                className="px-4 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:bg-gray-300 flex items-center gap-2"
                title="Test normalization (Ctrl+Enter)"
              >
                {testMutation.isLoading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                Test
                <ShortcutBadge keys="Ctrl+↵" className="hidden sm:inline-flex" />
              </button>
            </div>

            {/* Batch inputs */}
            {testInputs.length > 0 && (
              <div className="space-y-2 mb-3">
                <label className="text-sm font-medium text-gray-700 dark:text-gray-300">
                  Batch Test ({testInputs.length} items)
                </label>
                <div className="max-h-40 overflow-y-auto space-y-1">
                  {testInputs.map((input, i) => (
                    <div key={i} className="flex items-center gap-2 p-2 bg-gray-50 dark:bg-gray-700 rounded text-sm">
                      <span className="flex-1 truncate text-gray-700 dark:text-gray-300">{input}</span>
                      <button onClick={() => removeInput(i)} className="text-red-500 hover:text-red-700">
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Example buttons */}
            <div className="border-t dark:border-gray-700 pt-3">
              <div className="flex items-center justify-between mb-2">
                <label className="text-sm font-medium text-gray-700 dark:text-gray-300">Quick Examples</label>
                <button onClick={addAllExamples} className="text-xs text-primary-600 hover:text-primary-700">
                  Add all examples
                </button>
              </div>
              <div className="flex flex-wrap gap-2">
                {EXAMPLE_FILENAMES.slice(0, 4).map((example, i) => (
                  <button
                    key={i}
                    onClick={() => addExample(example)}
                    className="text-xs px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 rounded hover:bg-gray-200 dark:hover:bg-gray-600 truncate max-w-[200px]"
                    title={example}
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Results */}
          {results.length > 0 && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm overflow-hidden">
              <div className="p-4 border-b dark:border-gray-700 flex items-center justify-between">
                <h2 className="font-semibold text-gray-900 dark:text-white">
                  Results ({results.length})
                </h2>
                <button
                  onClick={() => setExpandedResults(expandedResults.size === results.length ? new Set() : new Set(results.map((_, i) => i)))}
                  className="text-sm text-primary-600 hover:text-primary-700"
                >
                  {expandedResults.size === results.length ? 'Collapse all' : 'Expand all'}
                </button>
              </div>
              
              <div className="divide-y dark:divide-gray-700">
                {results.map((result, i) => (
                  <div key={i} className="p-4">
                    {/* Summary row */}
                    <div 
                      className="flex items-center gap-3 cursor-pointer"
                      onClick={() => toggleExpand(i)}
                    >
                      {expandedResults.has(i) ? (
                        <ChevronDown className="w-5 h-5 text-gray-400" />
                      ) : (
                        <ChevronRight className="w-5 h-5 text-gray-400" />
                      )}
                      
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="text-sm text-gray-500 dark:text-gray-400 truncate max-w-[200px]" title={result.original}>
                            {result.original}
                          </span>
                          <ArrowRight className="w-4 h-4 text-gray-400 flex-shrink-0" />
                          <span className="text-sm font-medium text-green-600 dark:text-green-400 truncate max-w-[250px]" title={result.normalized}>
                            {result.normalized}
                          </span>
                        </div>
                      </div>
                      
                      <button
                        onClick={e => { e.stopPropagation(); copyResult(i, result.normalized) }}
                        className="p-1 text-gray-400 hover:text-primary-600"
                        title="Copy result"
                      >
                        {copied === i ? <Check className="w-4 h-4 text-green-500" /> : <Copy className="w-4 h-4" />}
                      </button>
                      
                      {result.steps.length > 0 && (
                        <span className="text-xs text-gray-400 bg-gray-100 dark:bg-gray-700 px-2 py-1 rounded-full">
                          {result.steps.length} steps
                        </span>
                      )}
                    </div>

                    {/* Expanded steps */}
                    {expandedResults.has(i) && result.steps.length > 0 && (
                      <div className="mt-4 ml-8 space-y-2">
                        <div className="text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                          Transformation Steps
                        </div>
                        {result.steps.map((step, j) => (
                          <div key={j} className="flex items-start gap-3 p-2 bg-gray-50 dark:bg-gray-700 rounded text-sm">
                            <span className="w-6 h-6 flex items-center justify-center bg-primary-100 dark:bg-primary-900 text-primary-600 dark:text-primary-400 rounded-full text-xs font-medium flex-shrink-0">
                              {j + 1}
                            </span>
                            <div className="flex-1 min-w-0">
                              <div className="font-medium text-gray-700 dark:text-gray-200 mb-1">
                                {step.step}
                              </div>
                              <div className="text-gray-500 dark:text-gray-400">
                                <span className="line-through">{step.before}</span>
                                <ArrowRight className="w-3 h-3 inline mx-2" />
                                <span className="text-green-600 dark:text-green-400">{step.after}</span>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    )}

                    {expandedResults.has(i) && result.steps.length === 0 && (
                      <div className="mt-4 ml-8 p-3 bg-yellow-50 dark:bg-yellow-900/20 rounded text-sm text-yellow-700 dark:text-yellow-400 flex items-center gap-2">
                        <Info className="w-4 h-4" />
                        No transformations applied - filename unchanged
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Empty state */}
          {results.length === 0 && !testMutation.isLoading && (
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm p-8 text-center">
              <Wand2 className="w-12 h-12 text-gray-300 dark:text-gray-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
                No Results Yet
              </h3>
              <p className="text-gray-600 dark:text-gray-400 mb-4">
                Enter a filename above or click an example to see how normalization works
              </p>
              <button
                onClick={addAllExamples}
                className="px-4 py-2 bg-primary-100 dark:bg-primary-900 text-primary-600 dark:text-primary-400 rounded-md hover:bg-primary-200 dark:hover:bg-primary-800"
              >
                Load example filenames
              </button>
            </div>
          )}
        </div>

        {/* Right Panel: Configuration */}
        <div className="space-y-4">
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm">
            <button
              onClick={() => setShowConfig(!showConfig)}
              className="w-full p-4 flex items-center justify-between"
            >
              <h2 className="font-semibold text-gray-900 dark:text-white flex items-center gap-2">
                <Settings className="w-5 h-5 text-primary-600" />
                Configuration
              </h2>
              <ChevronDown className={`w-5 h-5 text-gray-400 transition-transform ${showConfig ? 'rotate-180' : ''}`} />
            </button>

            {showConfig && (
              <div className="p-4 pt-0 border-t dark:border-gray-700 space-y-4">
                {/* Boolean options */}
                <div className="space-y-3">
                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.remove_leading_numbers}
                      onChange={e => updateConfig('remove_leading_numbers', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Remove leading numbers</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.move_numbers_to_end}
                      onChange={e => updateConfig('move_numbers_to_end', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Move numbers to end</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.replace_special_chars}
                      onChange={e => updateConfig('replace_special_chars', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Replace special characters</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.collapse_underscores}
                      onChange={e => updateConfig('collapse_underscores', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Collapse underscores</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.remove_single_letter_prefix}
                      onChange={e => updateConfig('remove_single_letter_prefix', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Remove single letter prefix</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.remove_brackets}
                      onChange={e => updateConfig('remove_brackets', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Remove brackets content</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.pad_numbers}
                      onChange={e => updateConfig('pad_numbers', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Pad numbers</span>
                  </label>

                  <label className="flex items-center gap-3 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={config.lowercase}
                      onChange={e => updateConfig('lowercase', e.target.checked)}
                      className="rounded"
                    />
                    <span className="text-sm text-gray-700 dark:text-gray-300">Convert to lowercase</span>
                  </label>
                </div>

                {/* Number padding width */}
                {config.pad_numbers && (
                  <div>
                    <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">
                      Number padding width: {config.number_padding_width}
                    </label>
                    <input
                      type="range"
                      min="1"
                      max="6"
                      value={config.number_padding_width}
                      onChange={e => updateConfig('number_padding_width', Number(e.target.value))}
                      className="w-full"
                    />
                    <div className="flex justify-between text-xs text-gray-400">
                      <span>1</span>
                      <span>6</span>
                    </div>
                  </div>
                )}

                {/* Unwanted prefixes */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Unwanted Prefixes
                  </label>
                  <div className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={newPrefix}
                      onChange={e => setNewPrefix(e.target.value)}
                      onKeyDown={e => e.key === 'Enter' && addPrefix()}
                      placeholder="Add prefix..."
                      className="flex-1 px-2 py-1 text-sm border border-gray-300 dark:border-gray-600 rounded dark:bg-gray-700 dark:text-white"
                    />
                    <button onClick={addPrefix} className="p-1 text-primary-600 hover:bg-primary-50 dark:hover:bg-primary-900 rounded">
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-1 max-h-24 overflow-y-auto">
                    {config.unwanted_prefixes.map((prefix, i) => (
                      <span key={i} className="inline-flex items-center gap-1 px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 text-xs rounded">
                        {prefix}
                        <button onClick={() => removePrefix(prefix)} className="text-red-500 hover:text-red-700">
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                </div>

                {/* Unwanted postfixes */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Unwanted Postfixes
                  </label>
                  <div className="flex gap-2 mb-2">
                    <input
                      type="text"
                      value={newPostfix}
                      onChange={e => setNewPostfix(e.target.value)}
                      onKeyDown={e => e.key === 'Enter' && addPostfix()}
                      placeholder="Add postfix..."
                      className="flex-1 px-2 py-1 text-sm border border-gray-300 dark:border-gray-600 rounded dark:bg-gray-700 dark:text-white"
                    />
                    <button onClick={addPostfix} className="p-1 text-primary-600 hover:bg-primary-50 dark:hover:bg-primary-900 rounded">
                      <Plus className="w-4 h-4" />
                    </button>
                  </div>
                  <div className="flex flex-wrap gap-1 max-h-24 overflow-y-auto">
                    {config.unwanted_postfixes.map((postfix, i) => (
                      <span key={i} className="inline-flex items-center gap-1 px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 text-xs rounded">
                        {postfix}
                        <button onClick={() => removePostfix(postfix)} className="text-red-500 hover:text-red-700">
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                </div>

                {/* Reset button */}
                <button
                  onClick={resetConfig}
                  className="w-full py-2 text-sm text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 border border-gray-200 dark:border-gray-600 rounded"
                >
                  Reset to defaults
                </button>
              </div>
            )}
          </div>

          {/* Help section */}
          <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
            <h3 className="font-medium text-blue-800 dark:text-blue-300 mb-2 flex items-center gap-2">
              <Info className="w-4 h-4" />
              How to use
            </h3>
            <ul className="text-sm text-blue-700 dark:text-blue-400 space-y-1">
              <li>• Enter a filename to see normalization result</li>
              <li>• Click on result to see step-by-step changes</li>
              <li>• Adjust config options and re-test instantly</li>
              <li>• Add custom prefixes/postfixes to remove</li>
              <li>• Use examples to test common patterns</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}
