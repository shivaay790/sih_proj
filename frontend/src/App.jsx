import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { RoadmapProvider } from './contexts/RoadmapContext'
import GovernmentHeader from './components/GovernmentHeader'
import GovernmentFooter from './components/GovernmentFooter'
import Home from './pages/Home'
import Companies from './pages/Companies'
import RoadmapPage from './pages/RoadmapPage'
import BotPage from './pages/BotPage'
import './App.css'

function App() {
  return (
    <RoadmapProvider>
      <Router>
        <div className="min-h-screen bg-gray-50 flex flex-col">
          <GovernmentHeader />
          <main className="flex-1">
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/companies" element={<Companies />} />
              <Route path="/roadmap" element={<RoadmapPage />} />
              <Route path="/bot" element={<BotPage />} />
            </Routes>
          </main>
          <GovernmentFooter />
        </div>
      </Router>
    </RoadmapProvider>
  )
}

export default App
