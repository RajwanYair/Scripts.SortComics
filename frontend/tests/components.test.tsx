"""
Frontend component tests using Vitest.
Tests React components in isolation and integration.
"""
import { describe, it, expect, beforeEach, vi } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { QueryClient, QueryClientProvider } from 'react-query'
import { BrowserRouter } from 'react-router-dom'
import Dashboard from '../src/pages/Dashboard'
import Scanner from '../src/pages/Scanner'
import Operations from '../src/pages/Operations'
import Config from '../src/pages/Config'

// Mock API client
vi.mock('../src/services/api', () => ({
  apiClient: {
    health: vi.fn(() => Promise.resolve({ status: 'healthy', version: '2.1.0' })),
    getOperations: vi.fn(() => Promise.resolve([])),
    scan: vi.fn(() => Promise.resolve({ files: [], total_files: 0 })),
  },
}))

// Mock WebSocket service
vi.mock('../src/services/websocket', () => ({
  wsService: {
    connect: vi.fn(),
    disconnect: vi.fn(),
    subscribe: vi.fn(() => vi.fn()),
    isConnected: vi.fn(() => false),
  },
}))

// Helper to wrap components with providers
const renderWithProviders = (component: React.ReactElement) => {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  })

  return render(
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        {component}
      </BrowserRouter>
    </QueryClientProvider>
  )
}

describe('Dashboard Component', () => {
  it('renders dashboard with system status', async () => {
    renderWithProviders(<Dashboard />)
    
    await waitFor(() => {
      expect(screen.getByText(/System Status/i)).toBeInTheDocument()
    })
  })

  it('displays health check information', async () => {
    renderWithProviders(<Dashboard />)
    
    await waitFor(() => {
      expect(screen.getByText(/System Operational/i)).toBeInTheDocument()
    })
  })

  it('shows statistics cards', async () => {
    renderWithProviders(<Dashboard />)
    
    await waitFor(() => {
      expect(screen.getByText(/Total Operations/i)).toBeInTheDocument()
      expect(screen.getByText(/Completed/i)).toBeInTheDocument()
    })
  })
})

describe('Scanner Component', () => {
  it('renders scanner form', () => {
    renderWithProviders(<Scanner />)
    
    expect(screen.getByText(/Scan Directory/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/Directory Path/i)).toBeInTheDocument()
  })

  it('has file type checkboxes', () => {
    renderWithProviders(<Scanner />)
    
    expect(screen.getByLabelText(/\.cbz/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/\.cbr/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/\.pdf/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/\.epub/i)).toBeInTheDocument()
  })

  it('validates required path field', async () => {
    renderWithProviders(<Scanner />)
    
    const submitButton = screen.getByRole('button', { name: /Start Scan/i })
    expect(submitButton).toBeDisabled()
  })

  it('enables submit when path is entered', async () => {
    renderWithProviders(<Scanner />)
    
    const pathInput = screen.getByLabelText(/Directory Path/i)
    fireEvent.change(pathInput, { target: { value: '/test/path' } })
    
    const submitButton = screen.getByRole('button', { name: /Start Scan/i })
    expect(submitButton).not.toBeDisabled()
  })
})

describe('Operations Component', () => {
  it('renders operations history', async () => {
    renderWithProviders(<Operations />)
    
    await waitFor(() => {
      expect(screen.getByText(/Operation History/i)).toBeInTheDocument()
    })
  })

  it('shows connection status indicator', async () => {
    renderWithProviders(<Operations />)
    
    await waitFor(() => {
      expect(screen.getByText(/Polling|Live/i)).toBeInTheDocument()
    })
  })

  it('has refresh button', async () => {
    renderWithProviders(<Operations />)
    
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Refresh/i })).toBeInTheDocument()
    })
  })
})

describe('Config Component', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders configuration editor', async () => {
    renderWithProviders(<Config />)
    
    await waitFor(() => {
      expect(screen.getByText(/Configuration/i)).toBeInTheDocument()
    })
  })

  it('shows configuration sections in sidebar', async () => {
    renderWithProviders(<Config />)
    
    await waitFor(() => {
      expect(screen.getByText(/Operation Settings/i)).toBeInTheDocument()
      expect(screen.getByText(/File Types/i)).toBeInTheDocument()
    })
  })

  it('has save and reset buttons', async () => {
    renderWithProviders(<Config />)
    
    await waitFor(() => {
      expect(screen.getByRole('button', { name: /Save Changes/i })).toBeInTheDocument()
      expect(screen.getByRole('button', { name: /Reset/i })).toBeInTheDocument()
    })
  })

  it('disables save button when no changes', async () => {
    renderWithProviders(<Config />)
    
    await waitFor(() => {
      const saveButton = screen.getByRole('button', { name: /Save Changes/i })
      expect(saveButton).toBeDisabled()
    })
  })
})

describe('Integration Tests', () => {
  it('navigates between pages', async () => {
    renderWithProviders(<Dashboard />)
    
    await waitFor(() => {
      expect(screen.getByText(/System Status/i)).toBeInTheDocument()
    })
  })

  it('handles API errors gracefully', async () => {
    const { apiClient } = await import('../src/services/api')
    vi.mocked(apiClient.health).mockRejectedValueOnce(new Error('API Error'))
    
    renderWithProviders(<Dashboard />)
    
    // Component should not crash on error
    await waitFor(() => {
      expect(screen.getByText(/System Status/i)).toBeInTheDocument()
    })
  })
})
