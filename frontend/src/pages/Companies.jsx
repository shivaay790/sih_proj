import React, { useState, useEffect } from 'react'
import axios from 'axios'
import CompanyCard from '../components/CompanyCard'
import ResumeParsingModal from '../components/ResumeParsingModal'
import TestModal from '../components/TestModal'
import RoadmapModal from '../components/RoadmapModal'
import ScraperModal from '../components/ScraperModal'

const API_BASE_URL = 'http://localhost:8000'

const Companies = () => {
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const [showTestModal, setShowTestModal] = useState(false)
  const [showRoadmapModal, setShowRoadmapModal] = useState(false)
  const [showScraperModal, setShowScraperModal] = useState(false)
  const [roadmapData, setRoadmapData] = useState(null)
  const [parsedResume, setParsedResume] = useState(null)

  useEffect(() => {
    fetchCompanies()
  }, [])

  const fetchCompanies = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/companies`)
      setCompanies(response.data)
    } catch (error) {
      console.error('Error fetching companies:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleApply = async (company) => {
    if (company.is_google) {
      setShowResumeModal(true)
    } else {
      // For other companies, just show a simple message
      alert(`Application for ${company.name} is not yet implemented.`)
    }
  }

  const handleResumeParsingComplete = (resumeData) => {
    setParsedResume(resumeData)
    setShowResumeModal(false)
    // Ask if user wants to take the test
    const takeTest = window.confirm(
      "Do you want to take an optional test to see your exact skill level?"
    )
    
    if (takeTest) {
      setShowTestModal(true)
    } else {
      // Skip test and go directly to roadmap
      fetchRoadmap('skip')
    }
  }

  const handleTestSubmit = (answers) => {
    setShowTestModal(false)
    fetchRoadmap('submit', answers)
  }

  const handleTestSkip = () => {
    setShowTestModal(false)
    fetchRoadmap('skip')
  }

  const fetchRoadmap = async (action, answers = null) => {
    try {
      let response
      if (action === 'submit') {
        response = await axios.post(`${API_BASE_URL}/submit-test`, {
          answers: answers,
          parsed_resume: parsedResume
        })
      } else {
        // Send parsed_resume as request body for skip-test
        response = await axios.post(`${API_BASE_URL}/skip-test`, parsedResume)
      }
      
      setRoadmapData(response.data)
      setShowRoadmapModal(true)
    } catch (error) {
      console.error('Error fetching roadmap:', error)
    }
  }

  const handleCloseRoadmap = () => {
    setShowRoadmapModal(false)
    setRoadmapData(null)
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="max-w-7xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-4">
          Available Companies
        </h1>
        <p className="text-lg text-gray-600 mb-4">
          Explore opportunities and apply to companies that match your skills
        </p>
        <button
          onClick={() => setShowScraperModal(true)}
          className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 font-semibold"
        >
          🕷️ Government Course Scraper
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
        {companies.map((company) => (
          <CompanyCard
            key={company.id}
            company={company}
            onApply={() => handleApply(company)}
          />
        ))}
      </div>

      {/* Modals */}
      {showResumeModal && (
        <ResumeParsingModal
          onComplete={handleResumeParsingComplete}
          onClose={() => setShowResumeModal(false)}
        />
      )}

      {showTestModal && (
        <TestModal
          onSubmit={handleTestSubmit}
          onSkip={handleTestSkip}
          onClose={() => setShowTestModal(false)}
        />
      )}

      {showRoadmapModal && roadmapData && (
        <RoadmapModal
          roadmapData={roadmapData}
          onClose={handleCloseRoadmap}
        />
      )}

      {showScraperModal && (
        <ScraperModal
          onClose={() => setShowScraperModal(false)}
        />
      )}
    </div>
  )
}

export default Companies
