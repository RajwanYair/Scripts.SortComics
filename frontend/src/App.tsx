import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from 'react-query'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Scanner from './pages/Scanner'
import Grouper from './pages/Grouper'
import Converter from './pages/Converter'
import Normalizer from './pages/Normalizer'
import Config from './pages/Config'
import Operations from './pages/Operations'
import Cloud from './pages/Cloud'
import NotFound from './pages/NotFound'
import ErrorBoundary from './components/ErrorBoundary'
import { ToastProvider } from './components/Toast'
import { KeyboardShortcutsModal, useKeyboardShortcutsHelp } from './components/KeyboardShortcuts'
import { useKeyboardShortcuts } from './hooks/useKeyboardShortcuts'
import { useTheme } from './hooks/useTheme'
import { PWAInstallBanner, PWAUpdateBanner, OfflineIndicator } from './components/PWA'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1,
      staleTime: 5 * 60 * 1000, // 5 minutes
    },
  },
})

// Global keyboard shortcuts wrapper
function GlobalShortcuts({ children }: { children: React.ReactNode }) {
  const navigate = useNavigate()
  const { setTheme } = useTheme()
  const shortcutsHelp = useKeyboardShortcutsHelp()

  // Navigation shortcuts
  useKeyboardShortcuts([
    { key: '1', ctrl: true, handler: () => navigate('/'), description: 'Dashboard' },
    { key: '2', ctrl: true, handler: () => navigate('/scan'), description: 'Scanner' },
    { key: '3', ctrl: true, handler: () => navigate('/group'), description: 'Grouper' },
    { key: '4', ctrl: true, handler: () => navigate('/convert'), description: 'Converter' },
    { key: '5', ctrl: true, handler: () => navigate('/normalizer'), description: 'Normalizer' },
    { key: '6', ctrl: true, handler: () => navigate('/config'), description: 'Config' },
    { key: '7', ctrl: true, handler: () => navigate('/operations'), description: 'Operations' },
    // Theme shortcuts
    { key: 'l', ctrl: true, shift: true, handler: () => setTheme('light'), description: 'Light mode' },
    { key: 'd', ctrl: true, shift: true, handler: () => setTheme('dark'), description: 'Dark mode' },
  ])

  return (
    <>
      {children}
      <KeyboardShortcutsModal isOpen={shortcutsHelp.isOpen} onClose={shortcutsHelp.close} />
      <PWAInstallBanner />
      <PWAUpdateBanner />
      <OfflineIndicator />
    </>
  )
}

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <ToastProvider>
          <Router>
            <GlobalShortcuts>
              <Routes>
                <Route path="/" element={<Layout />}>
                  <Route index element={<Dashboard />} />
                  <Route path="scan" element={<Scanner />} />
                  <Route path="group" element={<Grouper />} />
                  <Route path="convert" element={<Converter />} />
                  <Route path="normalizer" element={<Normalizer />} />
                  <Route path="config" element={<Config />} />
                  <Route path="operations" element={<Operations />} />
                  <Route path="cloud" element={<Cloud />} />
                  <Route path="*" element={<NotFound />} />
                </Route>
              </Routes>
            </GlobalShortcuts>
          </Router>
        </ToastProvider>
      </QueryClientProvider>
    </ErrorBoundary>
  )
}

export default App
