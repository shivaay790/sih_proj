import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { useRoadmap } from '../contexts/RoadmapContext'
import CompanyCard from '../components/CompanyCard'
import ResumeParsingModal from '../components/ResumeParsingModal'
import TestModal from '../components/TestModal'
import RoadmapModal from '../components/RoadmapModal'
import GovernmentCard from '../components/GovernmentCard'

const API_BASE_URL = 'http://localhost:8000'

const Companies = () => {
  const navigate = useNavigate()
  const { startLoading, stopLoading, setRoadmap } = useRoadmap()
  const [companies, setCompanies] = useState([])
  const [loading, setLoading] = useState(true)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const [showTestModal, setShowTestModal] = useState(false)
  const [showRoadmapModal, setShowRoadmapModal] = useState(false)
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
    
    // Start loading state
    startLoading()
    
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
      
      // Store data in context and navigate
      setRoadmap(response.data.structured_data)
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
      
      // Stop loading on error
      stopLoading()
      alert('Error fetching recommendation. Please try again.')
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
    <div className="bg-white">
      {/* Header Section */}
      <div 
        className="bg-gradient-to-r from-blue-600 to-blue-800 text-white relative"
        style={{
          backgroundImage: 'url(/assets/image_copy_3.png)',
          backgroundSize: 'cover',
          backgroundPosition: 'center',
          backgroundRepeat: 'no-repeat'
        }}
      >
        {/* Overlay for better text readability */}
        <div className="absolute inset-0 bg-gradient-to-r from-blue-600/80 to-blue-800/80"></div>
        <div className="relative z-10">
        <div className="container mx-auto px-4 py-12">
          <div className="text-center">
            <h1 className="text-4xl font-bold mb-4">
              Government Departments
            </h1>
            <p className="text-xl text-blue-100 mb-8 max-w-4xl mx-auto">
              Various government departments and ministries offering internship opportunities
            </p>
            <div className="grid md:grid-cols-3 gap-6 text-center">
              <div className="bg-white bg-opacity-10 rounded-lg p-4">
                <div className="text-3xl font-bold mb-2">{companies.length}</div>
                <div className="text-blue-100">Government Departments</div>
              </div>
              <div className="bg-white bg-opacity-10 rounded-lg p-4">
                <div className="text-3xl font-bold mb-2">50+</div>
                <div className="text-blue-100">Government Departments</div>
              </div>
              <div className="bg-white bg-opacity-10 rounded-lg p-4">
                <div className="text-3xl font-bold mb-2">1000+</div>
                <div className="text-blue-100">Available Positions</div>
              </div>
            </div>
          </div>
        </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-12">

        {/* Quick Info Cards */}
        <div className="grid md:grid-cols-3 gap-6 mb-12">
          <GovernmentCard
            icon="🏛️"
            title="Government Sector"
            description="Opportunities in various government departments and ministries"
            variant="primary"
          />
          <GovernmentCard
            icon="🏢"
            title="Private Sector"
            description="Leading technology companies and startups"
            variant="success"
          />
          <GovernmentCard
            icon="🎓"
            title="Educational Institutions"
            description="Research opportunities in premier institutes"
            variant="warning"
          />
        </div>

        {/* Companies Grid */}
        <div className="mb-8">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              Available Opportunities
            </h2>
            <p className="text-lg text-gray-600 max-w-3xl mx-auto">
              Browse through government departments and find the perfect internship opportunity
            </p>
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
        </div>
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
          parsedResume={parsedResume}
          companyId={selectedCompanyId}
          companyName={companies.find(c => c.id === selectedCompanyId)?.name}
        />
      )}

      {showRoadmapModal && (
        <RoadmapModal
          roadmapData={roadmapData}
          onClose={handleCloseRoadmap}
        />
      )}


    </div>
  )
}

export default Companies
