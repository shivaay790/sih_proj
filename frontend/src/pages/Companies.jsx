import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { useRoadmap } from '../contexts/RoadmapContext'
import CompanyCard from '../components/CompanyCard'
import ResumeParsingModal from '../components/ResumeParsingModal'
import TestModal from '../components/TestModal'
import RoadmapModal from '../components/RoadmapModal'
import GovernmentCard from '../components/GovernmentCard'
import { API_BASE_URL } from '../config'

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
      setLoading(true)
      const response = await axios.get(`${API_BASE_URL}/api/companies`)
      if (Array.isArray(response.data)) {
        setCompanies(response.data)
      } else if (response.data && Array.isArray(response.data.companies)) {
        setCompanies(response.data.companies)
      }
    } catch (error) {
      console.error('Error fetching companies from backend:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleApply = async (company) => {
    setSelectedCompanyId(company.id)
    setShowResumeModal(true)
  }

  const handleResumeParsingComplete = (resumeData, shouldTakeTest = null) => {
    setParsedResume(resumeData)
    setShowResumeModal(false)
    
    if (shouldTakeTest === true) {
      setShowTestModal(true)
    } else if (shouldTakeTest === false) {
      navigate('/roadmap')
    }
  }

  const handleTestSubmit = (answers) => {
    setShowTestModal(false)
    setTimeout(() => {
      navigate('/roadmap')
    }, 1000)
  }

  const handleTestSkip = () => {
    setShowTestModal(false)
    setTimeout(() => {
      navigate('/roadmap')
    }, 1000)
  }

  const handleCloseRoadmap = () => {
    setShowRoadmapModal(false)
    setRoadmapData(null)
  }

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-64 py-20">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        <span className="ml-3 text-gray-600">Loading opportunities...</span>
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
                Government & Partner Departments
              </h1>
              <p className="text-xl text-blue-100 mb-8 max-w-4xl mx-auto">
                Explore government ministries and partnered organizations offering internship opportunities
              </p>
              <div className="grid md:grid-cols-3 gap-6 text-center">
                <div className="bg-white bg-opacity-10 rounded-lg p-4 backdrop-blur-sm">
                  <div className="text-3xl font-bold mb-2">{companies.length}</div>
                  <div className="text-blue-100">Partner Organizations</div>
                </div>
                <div className="bg-white bg-opacity-10 rounded-lg p-4 backdrop-blur-sm">
                  <div className="text-3xl font-bold mb-2">50+</div>
                  <div className="text-blue-100">Government Initiatives</div>
                </div>
                <div className="bg-white bg-opacity-10 rounded-lg p-4 backdrop-blur-sm">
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
            description="Leading technology companies and public-private partnerships"
            variant="success"
          />
          <GovernmentCard
            icon="🎓"
            title="Educational Institutions"
            description="Research and technical opportunities in premier institutes"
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
              Browse through departments, upload your resume for real-time skill matching, and generate AI roadmaps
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
          companyName={companies.find(c => c.id === selectedCompanyId)?.company_name || companies.find(c => c.id === selectedCompanyId)?.name || "Google India"}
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
