import { useState } from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Operations from './pages/Operations'
import Files from './pages/Files'
import Config from './pages/Config'
import History from './pages/History'
import Layout from './components/Layout'
import FileBrowser from './components/FileBrowser'
import ConfigEditor from './components/ConfigEditor'
import HistoryViewer from './components/HistoryViewer'
import FormatConverter from './components/FormatConverter'

function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/operations" element={<Operations />} />
          <Route path="/files" element={<FileBrowser />} />
          <Route path="/config" element={<ConfigEditor />} />
          <Route path="/history" element={<HistoryViewer />} />
          <Route path="/convert" element={<FormatConverter />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  )
}

export default App
