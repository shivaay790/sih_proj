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
  const [loading, setLoading] = useState(false)
  const [showResumeModal, setShowResumeModal] = useState(false)
  const [showTestModal, setShowTestModal] = useState(false)
  const [showRoadmapModal, setShowRoadmapModal] = useState(false)
  const [roadmapData, setRoadmapData] = useState(null)
  const [parsedResume, setParsedResume] = useState(null)
  const [selectedCompanyId, setSelectedCompanyId] = useState(null)

  // Government and Public Sector Companies with Private Partners
  const companiesData = [
    {
      id: 1,
      company_name: "Asian Paints",
      name: "Asian Paints",
      sector: "Manufacturing",
      industry: "Paints & Coatings",
      core_technologies: ["Java", "Python", "SAP", "IoT", "Data Analytics", "Chemical Engineering"],
      internship_requirements: ["Java", "Python", "Data Analytics", "Deep Learning", "OOPS"],
      location: "Mumbai, Maharashtra",
      contact_email: "careers@asianpaints.com",
      logo: "/assets/asian_paints.jpg",
      description: "Leading paint and coatings company in India with a focus on innovation and technology.",
      website: "https://www.asianpaints.com",
      founded: 1942,
      employees: "50,000+",
      is_google: false
    },
    {
      id: 2,
      company_name: "Dell Technologies",
      name: "Dell Technologies",
      sector: "Technology",
      industry: "IT Hardware & Services",
      core_technologies: ["Python", "Java", "Cloud Computing", "AI/ML", "Cybersecurity", "DevOps"],
      internship_requirements: ["Python", "Machine Learning", "Cloud Computing", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      contact_email: "internships@dell.com",
      logo: "/assets/dell.jpg",
      description: "Global technology company providing IT infrastructure solutions and services.",
      website: "https://www.dell.com",
      founded: 1984,
      employees: "165,000+",
      is_google: false
    },
    {
      id: 3,
      company_name: "GAIL (India) Limited",
      name: "GAIL (India) Limited",
      sector: "Energy",
      industry: "Natural Gas",
      core_technologies: ["Python", "SAP", "Industrial Automation", "IoT", "Data Analytics", "Process Engineering"],
      internship_requirements: ["Python", "Data Analytics", "Industrial IoT", "Deep Learning", "OOPS"],
      location: "New Delhi, Delhi",
      contact_email: "recruitment@gail.co.in",
      logo: "/assets/gail.jpg",
      description: "India's flagship natural gas company, involved in gas transmission, distribution, and petrochemicals.",
      website: "https://www.gailonline.com",
      founded: 1984,
      employees: "13,000+",
      is_government: true,
      is_google: false
    },
    {
      id: 4,
      company_name: "HDFC Bank",
      name: "HDFC Bank",
      sector: "Banking",
      industry: "Financial Services",
      core_technologies: ["Java", "Python", "Oracle", "Spring Boot", "Microservices", "Blockchain"],
      internship_requirements: ["Java", "Spring Boot", "Microservices", "Deep Learning", "OOPS"],
      location: "Mumbai, Maharashtra",
      contact_email: "careers@hdfcbank.com",
      logo: "/assets/HDFC.jpg",
      description: "Leading private sector bank in India with a strong focus on technology and innovation.",
      website: "https://www.hdfcbank.com",
      founded: 1994,
      employees: "120,000+",
      is_google: false
    },
    {
      id: 5,
      company_name: "Nokia",
      name: "Nokia",
      sector: "Telecommunications",
      industry: "Network Equipment",
      core_technologies: ["C++", "Python", "5G", "Network Protocols", "Embedded Systems", "AI/ML"],
      internship_requirements: ["C++", "Network Programming", "5G Technology", "Deep Learning", "OOPS"],
      location: "Chennai, Tamil Nadu",
      contact_email: "careers.india@nokia.com",
      logo: "/assets/nokia.jpg",
      description: "Global leader in telecommunications technology and network infrastructure solutions.",
      website: "https://www.nokia.com",
      founded: 1865,
      employees: "90,000+",
      is_google: false
    },
    {
      id: 6,
      company_name: "Shirke Construction",
      name: "Shirke Construction",
      sector: "Construction",
      industry: "Infrastructure Development",
      core_technologies: ["AutoCAD", "Project Management", "BIM", "IoT", "Construction Tech", "Data Analytics"],
      internship_requirements: ["AutoCAD", "Project Management", "Construction Management", "Prolog Programming", "OOPS"],
      location: "Pune, Maharashtra",
      contact_email: "careers@shirke.co.in",
      logo: "/assets/shirke.jpg",
      description: "Leading construction and infrastructure development company in Western India.",
      website: "https://www.shirke.co.in",
      founded: 1985,
      employees: "5,000+",
      is_google: false
    },
    {
      id: 7,
      company_name: "Wipro",
      name: "Wipro",
      sector: "IT Services",
      industry: "Information Technology",
      core_technologies: ["Java", "Python", "Cloud", "AI/ML", "Blockchain", "DevOps"],
      internship_requirements: ["Java", "Python", "Cloud Computing", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      contact_email: "campushiring@wipro.com",
      logo: "/assets/wipro.jpg",
      description: "Global information technology, consulting and business process services company.",
      website: "https://www.wipro.com",
      founded: 1945,
      employees: "240,000+",
      is_google: false
    },
    {
      id: 8,
      company_name: "Google India",
      name: "Google India",
      sector: "Technology",
      industry: "Internet Services",
      core_technologies: ["Python", "Java", "Go", "Kubernetes", "TensorFlow", "BigQuery"],
      internship_requirements: ["Python", "Machine Learning", "TensorFlow", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      contact_email: "internships@google.com",
      logo: "/assets/google.png",
      description: "Global technology company specializing in Internet-related services and products.",
      website: "https://www.google.com/intl/en_in/",
      founded: 1998,
      employees: "150,000+",
      is_google: true
    },
    {
      id: 9,
      company_name: "Microsoft India",
      name: "Microsoft India",
      sector: "Technology",
      industry: "Software & Cloud Services",
      core_technologies: ["C#", "Azure", "TypeScript", "React", "SQL Server", "AI/ML"],
      internship_requirements: ["C#", "Azure", "Machine Learning", "Deep Learning", "OOPS"],
      location: "Hyderabad, Telangana",
      contact_email: "careers@microsoft.com",
      logo: "/assets/microsoft.png",
      description: "Global technology company developing software, services, devices and solutions.",
      website: "https://www.microsoft.com/en-in/",
      founded: 1975,
      employees: "220,000+",
      is_google: false
    }
  ]

  useEffect(() => {
    // Set the companies data directly instead of fetching from API
    setCompanies(companiesData)
    setLoading(false)
  }, [])

  // Function kept for potential future API integration
  const fetchCompanies = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/companies`)
      setCompanies(response.data)
    } catch (error) {
      console.error('Error fetching companies:', error)
      // Fallback to local data if API fails
      setCompanies(companiesData)
    } finally {
      setLoading(false)
    }
  }

  const handleApply = async (company) => {
    // All companies now support the hardcoded resume parsing flow
    setSelectedCompanyId(company.id)
    setShowResumeModal(true)
  }

  const handleResumeParsingComplete = (resumeData, shouldTakeTest = null) => {
    setParsedResume(resumeData)
    setShowResumeModal(false)
    
    if (shouldTakeTest === true) {
      setShowTestModal(true)
    } else if (shouldTakeTest === false) {
      // Skip test and go directly to roadmap
      navigate('/roadmap')
    }
    // If shouldTakeTest is null, do nothing (user hasn't chosen yet)
  }

  const handleTestSubmit = (answers) => {
    setShowTestModal(false)
    // Simple 1-second delay before redirecting to roadmap
    setTimeout(() => {
      navigate('/roadmap')
    }, 1000)
  }

  const handleTestSkip = () => {
    setShowTestModal(false)
    // Simple 1-second delay before redirecting to roadmap
    setTimeout(() => {
      navigate('/roadmap')
    }, 1000)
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
