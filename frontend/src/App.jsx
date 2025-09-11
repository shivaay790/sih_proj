import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { RoadmapProvider } from './contexts/RoadmapContext'
import { AuthProvider } from './contexts/AuthContext'
import GovernmentHeader from './components/GovernmentHeader'
import GovernmentFooter from './components/GovernmentFooter'
import Home from './pages/Home'
import Companies from './pages/Companies'
import RoadmapPage from './pages/RoadmapPage'
import BotPage from './pages/BotPage'
import AuthPage from './pages/AuthPage'
import StudentDashboard from './pages/StudentDashboard'
import './App.css'

function App() {
  return (
    <AuthProvider>
      <RoadmapProvider>
        <Router>
          <div className="min-h-screen bg-gray-50 flex flex-col">
            <Routes>
              {/* Auth page with its own layout */}
              <Route path="/auth" element={<AuthPage />} />
              
              {/* Dashboard with its own layout */}
              <Route path="/dashboard" element={<StudentDashboard />} />
              
              {/* Main app pages with header/footer */}
              <Route path="/*" element={
                <>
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
                </>
              } />
            </Routes>
          </div>
        </Router>
      </RoadmapProvider>
    </AuthProvider>
  )
}

export default App
