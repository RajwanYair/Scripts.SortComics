import React, { Component, ReactNode } from 'react'
import { AlertTriangle, RefreshCw, Home, ChevronDown, Copy, Check } from 'lucide-react'

interface Props {
  children: ReactNode
  fallback?: ReactNode
}

interface State {
  hasError: boolean
  error: Error | null
  errorInfo: React.ErrorInfo | null
  showDetails: boolean
  copied: boolean
}

class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props)
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
      showDetails: false,
      copied: false
    }
  }

  static getDerivedStateFromError(error: Error): Partial<State> {
    return { hasError: true, error }
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    this.setState({ errorInfo })
    
    // Log error to console for debugging
    console.error('Error Boundary caught an error:', error, errorInfo)
    
    // In production, you could send this to an error tracking service
    // Example: Sentry.captureException(error, { extra: errorInfo })
  }

  handleReset = () => {
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
      showDetails: false
    })
  }

  handleCopyError = async () => {
    const { error, errorInfo } = this.state
    const errorText = `
Error: ${error?.message}
Stack: ${error?.stack}
Component Stack: ${errorInfo?.componentStack}
    `.trim()

    try {
      await navigator.clipboard.writeText(errorText)
      this.setState({ copied: true })
      setTimeout(() => this.setState({ copied: false }), 2000)
    } catch (err) {
      console.error('Failed to copy error:', err)
    }
  }

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback
      }

      const { error, errorInfo, showDetails, copied } = this.state

      return (
        <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900 p-6">
          <div className="max-w-lg w-full bg-white dark:bg-gray-800 rounded-lg shadow-xl overflow-hidden">
            {/* Header */}
            <div className="bg-red-500 p-6 text-white">
              <div className="flex items-center gap-4">
                <div className="p-3 bg-red-600 rounded-full">
                  <AlertTriangle className="w-8 h-8" />
                </div>
                <div>
                  <h1 className="text-xl font-bold">Something went wrong</h1>
                  <p className="text-red-100 text-sm mt-1">
                    An unexpected error occurred
                  </p>
                </div>
              </div>
            </div>

            {/* Content */}
            <div className="p-6">
              <p className="text-gray-600 dark:text-gray-300 mb-6">
                We're sorry, but something went wrong. Please try refreshing the page or returning to the home page.
              </p>

              {/* Action Buttons */}
              <div className="flex gap-3 mb-6">
                <button
                  onClick={this.handleReset}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors"
                >
                  <RefreshCw className="w-4 h-4" />
                  Try Again
                </button>
                <a
                  href="/"
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
                >
                  <Home className="w-4 h-4" />
                  Go Home
                </a>
              </div>

              {/* Error Details (Collapsible) */}
              <div className="border dark:border-gray-700 rounded-lg overflow-hidden">
                <button
                  onClick={() => this.setState({ showDetails: !showDetails })}
                  className="w-full flex items-center justify-between px-4 py-3 bg-gray-50 dark:bg-gray-700 hover:bg-gray-100 dark:hover:bg-gray-600 transition-colors"
                >
                  <span className="text-sm font-medium text-gray-700 dark:text-gray-200">
                    Error Details
                  </span>
                  <ChevronDown
                    className={`w-5 h-5 text-gray-500 transition-transform ${
                      showDetails ? 'rotate-180' : ''
                    }`}
                  />
                </button>

                {showDetails && (
                  <div className="p-4 bg-gray-900 text-gray-100">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-xs text-gray-400 uppercase tracking-wider">
                        Error Message
                      </span>
                      <button
                        onClick={this.handleCopyError}
                        className="flex items-center gap-1 text-xs text-gray-400 hover:text-white transition-colors"
                      >
                        {copied ? (
                          <>
                            <Check className="w-3 h-3" />
                            Copied!
                          </>
                        ) : (
                          <>
                            <Copy className="w-3 h-3" />
                            Copy
                          </>
                        )}
                      </button>
                    </div>
                    <pre className="text-sm text-red-400 mb-4 whitespace-pre-wrap break-words">
                      {error?.message}
                    </pre>

                    {error?.stack && (
                      <>
                        <span className="text-xs text-gray-400 uppercase tracking-wider">
                          Stack Trace
                        </span>
                        <pre className="text-xs text-gray-400 mt-2 max-h-40 overflow-y-auto whitespace-pre-wrap break-words">
                          {error.stack}
                        </pre>
                      </>
                    )}

                    {errorInfo?.componentStack && (
                      <>
                        <span className="text-xs text-gray-400 uppercase tracking-wider mt-4 block">
                          Component Stack
                        </span>
                        <pre className="text-xs text-gray-400 mt-2 max-h-40 overflow-y-auto whitespace-pre-wrap break-words">
                          {errorInfo.componentStack}
                        </pre>
                      </>
                    )}
                  </div>
                )}
              </div>
            </div>

            {/* Footer */}
            <div className="px-6 py-4 bg-gray-50 dark:bg-gray-700 border-t dark:border-gray-600">
              <p className="text-xs text-gray-500 dark:text-gray-400 text-center">
                If this problem persists, please contact support or{' '}
                <a
                  href="https://github.com/your-repo/issues"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary-600 hover:underline"
                >
                  report an issue
                </a>
                .
              </p>
            </div>
          </div>
        </div>
      )
    }

    return this.props.children
  }
}

export default ErrorBoundary
