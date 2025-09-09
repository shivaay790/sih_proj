import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import CompanyCard from '../components/CompanyCard'
import ResumeParsingModal from '../components/ResumeParsingModal'
import TestModal from '../components/TestModal'
import RoadmapModal from '../components/RoadmapModal'
import ScraperModal from '../components/ScraperModal'

const API_BASE_URL = 'http://localhost:8000'

const Companies = () => {
  const navigate = useNavigate()
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const [showTestModal, setShowTestModal] = useState(false)
  const [showRoadmapModal, setShowRoadmapModal] = useState(false)
  const [showScraperModal, setShowScraperModal] = useState(false)
  const [roadmapData, setRoadmapData] = useState(null)
  const [parsedResume, setParsedResume] = useState(null)
  const [selectedCompanyId, setSelectedCompanyId] = useState(null)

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
      setSelectedCompanyId(company.id)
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
      // Skip test and go directly to structured recommendation
      fetchStructuredRecommendation()
    }
  }

  const handleTestSubmit = (answers) => {
    setShowTestModal(false)
    // For now, we'll use the structured recommendation even after test
    // You can modify this to use test results if needed
    fetchStructuredRecommendation()
  }

  const handleTestSkip = () => {
    setShowTestModal(false)
    fetchStructuredRecommendation()
  }


  const fetchStructuredRecommendation = async () => {
    console.log("=" * 80)
    console.log("🌐 STARTING FRONTEND: fetchStructuredRecommendation")
    console.log("=" * 80)
    console.log(`📋 Selected Company ID: ${selectedCompanyId}`)
    console.log(`📄 Parsed Resume Data:`, parsedResume)
    console.log(`🔗 API Endpoint: ${API_BASE_URL}/recommend-internship-structured`)
    
    try {
      console.log("📤 Sending POST request to backend...")
      const requestPayload = {
        company_id: selectedCompanyId,
        parsed_resume: parsedResume
      }
      console.log("📦 Request payload:", requestPayload)
      
      const response = await axios.post(`${API_BASE_URL}/recommend-internship-structured`, requestPayload)
      
      console.log("📥 Received response from backend:")
      console.log("   Status:", response.status)
      console.log("   Response data:", response.data)
      console.log(`   Structured data recommendations count: ${response.data.structured_data?.recommendations?.length || 0}`)
      
      if (response.data.structured_data) {
        console.log("📊 Structured data details:")
        console.log("   - Roadmap title:", response.data.structured_data.roadmapTitle)
        console.log("   - Company name:", response.data.structured_data.company?.name)
        console.log("   - Total steps:", response.data.structured_data.totalSteps)
        console.log("   - Recommendations:", response.data.structured_data.recommendations?.map(r => r.title))
      }
      
      console.log("🧭 Navigating to roadmap page...")
      console.log("📊 Data being passed to roadmap:", response.data.structured_data)
      // Navigate to new roadmap page with the structured data
      navigate('/roadmap', { 
        state: { 
          recommendationData: response.data.structured_data 
        } 
      })
      console.log("✅ Navigation completed successfully")
      console.log("🔍 Check if you're now on the roadmap page at /roadmap")
      console.log("=" * 80)
      console.log("✅ COMPLETED FRONTEND: fetchStructuredRecommendation")
      console.log("=" * 80)
    } catch (error) {
      console.error("❌ Error in fetchStructuredRecommendation:")
      console.error("   Error message:", error.message)
      console.error("   Error response:", error.response?.data)
      console.error("   Error status:", error.response?.status)
      alert('Error fetching recommendation. Please try again.')
    }
  }

  const handleCloseRoadmap = () => {
    setShowRoadmapModal(false)
    setRoadmapData(null)
  }

  // Test function to directly navigate to roadmap with sample data
  const testRoadmapNavigation = () => {
    console.log("🧪 Testing roadmap navigation with sample data...")
    const sampleData = {
      roadmapTitle: "Test Company Internship Skill Development Roadmap",
      generatedAt: new Date().toISOString(),
      company: {
        name: "Test Company",
        requirements: ["Python", "Machine Learning"]
      },
      candidate: {
        name: "Test User",
        skills: ["JavaScript"]
      },
      recommendations: [
        {
          id: 1,
          rank: 1,
          title: "Python Fundamentals",
          description: "Learn Python programming basics",
          duration: "2-4 weeks",
          category: "Programming",
          relevance: 0.9,
          resources: [
            {
              title: "Python for Beginners",
              provider: "Coursera",
              url: "https://coursera.org/python-basics",
              type: "course"
            }
          ],
          tags: ["Beginner", "Programming"],
          prerequisites: []
        }
      ],
      summary: "Complete 1 skill to meet Test Company requirements",
      totalSteps: 1
    }
    
    navigate('/roadmap', { 
      state: { 
        recommendationData: sampleData 
      } 
    })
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
        <div className="flex gap-4 justify-center">
          <button
            onClick={() => setShowScraperModal(true)}
            className="px-6 py-3 bg-purple-600 text-white rounded-lg hover:bg-purple-700 font-semibold"
          >
            🕷️ Government Course Scraper
          </button>
          <button
            onClick={testRoadmapNavigation}
            className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 font-semibold"
          >
            🧪 Test Roadmap Navigation
          </button>
        </div>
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
        <RecommendationRoadmap
          recommendationData={roadmapData}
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
