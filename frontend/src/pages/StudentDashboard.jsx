import React, { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import { useRoadmap } from '../contexts/RoadmapContext'
import { useNavigate } from 'react-router-dom'
import ResumeBuilder from '../components/ResumeBuilder'
import axios from 'axios'

const StudentDashboard = () => {
  const { user, logout } = useAuth()
  const { generateDemoRoadmap } = useRoadmap()
  const navigate = useNavigate()
  const [activeTab, setActiveTab] = useState('overview')
  const [filteredCompanies, setFilteredCompanies] = useState([])
  const [userSkills, setUserSkills] = useState([])
  const [loading, setLoading] = useState(false)

  if (!user) {
    navigate('/auth')
    return null
  }

  const profile = user.profile

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  const getInitials = (firstName, lastName) => {
    return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase()
  }

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric'
    })
  }

  // Government and Public Sector Companies with Private Partners
  const companiesData = [
    {
      id: 1,
      company_name: "Asian Paints",
      sector: "Manufacturing",
      industry: "Paints & Coatings",
      core_technologies: ["Java", "Python", "SAP", "IoT", "Data Analytics", "Chemical Engineering"],
      internship_requirements: ["Java", "Python", "Data Analytics", "Deep Learning", "OOPS"],
      location: "Mumbai, Maharashtra",
      logo: "/assets/asian_paints.jpg",
      match_score: 0
    },
    {
      id: 2,
      company_name: "Dell Technologies",
      sector: "Technology",
      industry: "IT Hardware & Services",
      core_technologies: ["Python", "Java", "Cloud Computing", "AI/ML", "Cybersecurity", "DevOps"],
      internship_requirements: ["Python", "Machine Learning", "Cloud Computing", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      logo: "/assets/dell.jpg",
      match_score: 0
    },
    {
      id: 3,
      company_name: "GAIL (India) Limited",
      sector: "Energy",
      industry: "Natural Gas",
      core_technologies: ["Python", "SAP", "Industrial Automation", "IoT", "Data Analytics", "Process Engineering"],
      internship_requirements: ["Python", "Data Analytics", "Industrial IoT", "Deep Learning", "OOPS"],
      location: "New Delhi, Delhi",
      logo: "/assets/gail.jpg",
      match_score: 0
    },
    {
      id: 4,
      company_name: "HDFC Bank",
      sector: "Banking",
      industry: "Financial Services",
      core_technologies: ["Java", "Python", "Oracle", "Spring Boot", "Microservices", "Blockchain"],
      internship_requirements: ["Java", "Spring Boot", "Microservices", "Deep Learning", "OOPS"],
      location: "Mumbai, Maharashtra",
      logo: "/assets/HDFC.jpg",
      match_score: 0
    },
    {
      id: 5,
      company_name: "Nokia",
      sector: "Telecommunications",
      industry: "Network Equipment",
      core_technologies: ["C++", "Python", "5G", "Network Protocols", "Embedded Systems", "AI/ML"],
      internship_requirements: ["C++", "Network Programming", "5G Technology", "Deep Learning", "OOPS"],
      location: "Chennai, Tamil Nadu",
      logo: "/assets/nokia.jpg",
      match_score: 0
    },
    {
      id: 6,
      company_name: "Shirke Construction",
      sector: "Construction",
      industry: "Infrastructure Development",
      core_technologies: ["AutoCAD", "Project Management", "BIM", "IoT", "Construction Tech", "Data Analytics"],
      internship_requirements: ["AutoCAD", "Project Management", "Construction Management", "Prolog Programming", "OOPS"],
      location: "Pune, Maharashtra",
      logo: "/assets/shirke.jpg",
      match_score: 0
    },
    {
      id: 7,
      company_name: "Wipro",
      sector: "IT Services",
      industry: "Information Technology",
      core_technologies: ["Java", "Python", "Cloud", "AI/ML", "Blockchain", "DevOps"],
      internship_requirements: ["Java", "Python", "Cloud Computing", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      logo: "/assets/wipro.jpg",
      match_score: 0
    },
    {
      id: 8,
      company_name: "Google India",
      sector: "Technology",
      industry: "Internet Services",
      core_technologies: ["Python", "Java", "Go", "Kubernetes", "TensorFlow", "BigQuery"],
      internship_requirements: ["Python", "Machine Learning", "TensorFlow", "Deep Learning", "OOPS"],
      location: "Bangalore, Karnataka",
      logo: "/assets/google.png",
      match_score: 0
    },
    {
      id: 9,
      company_name: "Microsoft India",
      sector: "Technology",
      industry: "Software & Cloud Services",
      core_technologies: ["C#", "Azure", "TypeScript", "React", "SQL Server", "AI/ML"],
      internship_requirements: ["C#", "Azure", "Machine Learning", "Deep Learning", "OOPS"],
      location: "Hyderabad, Telangana",
      logo: "/assets/microsoft.png",
      match_score: 0
    }
  ]

  // Get user skills from profile or demo skills
  const getUserSkills = () => {
    // Demo skills for Demo Student or extract from user profile
    if (profile?.firstName === 'Demo' && profile?.lastName === 'Student') {
      return [
        'Python', 'Machine Learning', 'Deep Learning', 'React', 'JavaScript', 
        'HTML', 'CSS', 'Git', 'SQL', 'Data Analysis', 'Java', 'Node.js',
        'Spring Boot', 'Azure', 'TensorFlow', 'C++', 'Cloud Computing'
      ]
    }
    
    // Try to extract from user profile or return default skills
    return profile?.skills || [
      'Python', 'JavaScript', 'React', 'HTML', 'CSS', 'Git', 'Java', 'Machine Learning'
    ]
  }

  // Define missing skills that should be recommended for learning
  const getMissingSkills = (userSkills) => {
    const recommendedSkills = [
      'Prolog Programming', 'Deep Learning', 'OOPS', 'Microservices', 
      'Cloud Computing', 'DevOps', 'Blockchain', '5G Technology',
      'Industrial IoT', 'AutoCAD', 'Construction Management'
    ]
    
    return recommendedSkills.filter(skill => 
      !userSkills.some(userSkill => 
        userSkill.toLowerCase().includes(skill.toLowerCase()) ||
        skill.toLowerCase().includes(userSkill.toLowerCase())
      )
    )
  }

  // Calculate skill match score between user skills and company requirements
  const calculateSkillMatch = (userSkillsList, companyRequirements) => {
    if (!userSkillsList.length || !companyRequirements.length) return 0
    
    const userSkillsLower = userSkillsList.map(skill => skill.toLowerCase())
    const requirementsLower = companyRequirements.map(req => req.toLowerCase())
    
    const matches = requirementsLower.filter(req => 
      userSkillsLower.some(skill => 
        skill.includes(req) || req.includes(skill) ||
        skill === req || 
        (req === 'oops' && (skill.includes('object oriented') || skill.includes('oop'))) ||
        (req === 'deep learning' && skill.includes('machine learning')) ||
        (req === 'machine learning' && skill.includes('ml'))
      )
    )
    
    return Math.round((matches.length / requirementsLower.length) * 100)
  }

  // Filter and sort companies by skill match
  const filterCompaniesBySkills = () => {
    const skills = getUserSkills()
    setUserSkills(skills)
    
    const companiesWithScores = companiesData.map(company => ({
      ...company,
      match_score: calculateSkillMatch(skills, company.internship_requirements)
    }))
    
    // Sort by match score and take top 5
    const sortedCompanies = companiesWithScores
      .sort((a, b) => b.match_score - a.match_score)
      .slice(0, 5)
    
    setFilteredCompanies(sortedCompanies)
  }

  // Effect to load filtered companies when component mounts
  useEffect(() => {
    filterCompaniesBySkills()
  }, [profile])

  const AnalyticsTab = () => (
    <div className="space-y-6">
      {/* Analytics Header */}
      <div className="bg-gradient-to-r from-indigo-500 to-purple-600 rounded-2xl p-8 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-3xl font-bold mb-2">Analytics Dashboard</h2>
            <p className="text-indigo-100">Track your progress and performance insights</p>
          </div>
          <div className="text-right">
            <div className="text-2xl font-bold">92%</div>
            <div className="text-sm text-indigo-100">Overall Score</div>
          </div>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <div className="bg-blue-100 p-3 rounded-full">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
              </svg>
            </div>
            <span className="text-green-500 text-sm font-medium">+12%</span>
          </div>
          <div className="text-2xl font-bold text-gray-800 mb-1">85%</div>
          <div className="text-sm text-gray-600">Learning Progress</div>
          <div className="mt-3 bg-gray-200 rounded-full h-2">
            <div className="bg-blue-500 h-2 rounded-full" style={{ width: '85%' }}></div>
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <div className="bg-green-100 p-3 rounded-full">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <span className="text-green-500 text-sm font-medium">+3</span>
          </div>
          <div className="text-2xl font-bold text-gray-800 mb-1">7</div>
          <div className="text-sm text-gray-600">Courses Completed</div>
          <div className="mt-3 text-xs text-gray-500">This month: 3 courses</div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <div className="bg-purple-100 p-3 rounded-full">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <span className="text-blue-500 text-sm font-medium">42hrs</span>
          </div>
          <div className="text-2xl font-bold text-gray-800 mb-1">156</div>
          <div className="text-sm text-gray-600">Hours Studied</div>
          <div className="mt-3 text-xs text-gray-500">Avg: 4.2hrs/week</div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <div className="bg-yellow-100 p-3 rounded-full">
              <svg className="w-6 h-6 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            </div>
            <span className="text-orange-500 text-sm font-medium">Level 4</span>
          </div>
          <div className="text-2xl font-bold text-gray-800 mb-1">1,250</div>
          <div className="text-sm text-gray-600">XP Points</div>
          <div className="mt-3 text-xs text-gray-500">750 to next level</div>
        </div>
      </div>

      {/* Charts and Progress */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Learning Progress Chart */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-6">Weekly Learning Activity</h3>
          <div className="space-y-4">
            {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day, index) => {
              const hours = [3.5, 2.8, 4.2, 1.5, 5.0, 2.0, 3.8][index];
              const percentage = (hours / 5) * 100;
              return (
                <div key={day} className="flex items-center space-x-4">
                  <div className="w-8 text-sm font-medium text-gray-600">{day}</div>
                  <div className="flex-1">
                    <div className="bg-gray-200 rounded-full h-3">
                      <div 
                        className="bg-gradient-to-r from-blue-400 to-blue-600 h-3 rounded-full transition-all duration-500" 
                        style={{ width: `${percentage}%` }}
                      ></div>
                    </div>
                  </div>
                  <div className="w-12 text-sm text-gray-500">{hours}h</div>
                </div>
              );
            })}
          </div>
          <div className="mt-6 flex justify-between text-sm text-gray-500">
            <span>Total: 22.8 hours</span>
            <span>Goal: 25 hours</span>
          </div>
        </div>

        {/* Skill Progress */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-6">Skill Mastery</h3>
          <div className="space-y-6">
            {[
              { skill: 'Deep Learning', progress: 85, level: 'Advanced' },
              { skill: 'Python', progress: 92, level: 'Expert' },
              { skill: 'React', progress: 78, level: 'Intermediate' },
              { skill: 'Node.js', progress: 65, level: 'Intermediate' },
              { skill: 'Machine Learning', progress: 88, level: 'Advanced' }
            ].map(({ skill, progress, level }) => (
              <div key={skill}>
                <div className="flex justify-between items-center mb-2">
                  <span className="text-sm font-medium text-gray-700">{skill}</span>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    level === 'Expert' ? 'bg-green-100 text-green-800' :
                    level === 'Advanced' ? 'bg-blue-100 text-blue-800' :
                    'bg-yellow-100 text-yellow-800'
                  }`}>
                    {level}
                  </span>
                </div>
                <div className="bg-gray-200 rounded-full h-2">
                  <div 
                    className={`h-2 rounded-full transition-all duration-700 ${
                      level === 'Expert' ? 'bg-green-500' :
                      level === 'Advanced' ? 'bg-blue-500' :
                      'bg-yellow-500'
                    }`}
                    style={{ width: `${progress}%` }}
                  ></div>
                </div>
                <div className="text-right text-xs text-gray-500 mt-1">{progress}%</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Application Status and Goals */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Application Status */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Application Status</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-green-50 rounded-lg">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-green-500 rounded-full mr-3"></div>
                <span className="text-sm font-medium">Accepted</span>
              </div>
              <span className="text-green-600 font-bold">2</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-yellow-50 rounded-lg">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-yellow-500 rounded-full mr-3"></div>
                <span className="text-sm font-medium">Pending</span>
              </div>
              <span className="text-yellow-600 font-bold">3</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-blue-50 rounded-lg">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-blue-500 rounded-full mr-3"></div>
                <span className="text-sm font-medium">Interview</span>
              </div>
              <span className="text-blue-600 font-bold">1</span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-gray-500 rounded-full mr-3"></div>
                <span className="text-sm font-medium">Rejected</span>
              </div>
              <span className="text-gray-600 font-bold">1</span>
            </div>
          </div>
        </div>

        {/* Monthly Goals */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Monthly Goals</h3>
          <div className="space-y-4">
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>Complete 4 Courses</span>
                <span className="text-green-600 font-medium">3/4</span>
              </div>
              <div className="bg-gray-200 rounded-full h-2">
                <div className="bg-green-500 h-2 rounded-full" style={{ width: '75%' }}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>Study 100 Hours</span>
                <span className="text-blue-600 font-medium">78/100</span>
              </div>
              <div className="bg-gray-200 rounded-full h-2">
                <div className="bg-blue-500 h-2 rounded-full" style={{ width: '78%' }}></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between text-sm mb-2">
                <span>Apply to 10 Internships</span>
                <span className="text-purple-600 font-medium">7/10</span>
              </div>
              <div className="bg-gray-200 rounded-full h-2">
                <div className="bg-purple-500 h-2 rounded-full" style={{ width: '70%' }}></div>
              </div>
            </div>
          </div>
        </div>

        {/* Achievement Badges */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Recent Achievements</h3>
          <div className="grid grid-cols-2 gap-3">
            <div className="text-center p-3 bg-yellow-50 rounded-lg">
              <div className="text-2xl mb-2">🏆</div>
              <div className="text-xs font-medium text-gray-700">Top Performer</div>
              <div className="text-xs text-gray-500">This Week</div>
            </div>
            <div className="text-center p-3 bg-blue-50 rounded-lg">
              <div className="text-2xl mb-2">🎯</div>
              <div className="text-xs font-medium text-gray-700">Goal Crusher</div>
              <div className="text-xs text-gray-500">2 days ago</div>
            </div>
            <div className="text-center p-3 bg-green-50 rounded-lg">
              <div className="text-2xl mb-2">📚</div>
              <div className="text-xs font-medium text-gray-700">Quick Learner</div>
              <div className="text-xs text-gray-500">1 week ago</div>
            </div>
            <div className="text-center p-3 bg-purple-50 rounded-lg">
              <div className="text-2xl mb-2">🚀</div>
              <div className="text-xs font-medium text-gray-700">Rising Star</div>
              <div className="text-xs text-gray-500">2 weeks ago</div>
            </div>
          </div>
        </div>
      </div>

      {/* AI Recommendations */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">AI Recommendations</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 bg-blue-50 rounded-lg border-l-4 border-blue-400">
            <div className="flex items-center mb-2">
              <svg className="w-5 h-5 text-blue-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              <span className="font-medium text-blue-800">Skill Focus</span>
            </div>
            <p className="text-sm text-blue-700">Focus on Deep Learning this week to match Google's requirements</p>
          </div>
          <div className="p-4 bg-green-50 rounded-lg border-l-4 border-green-400">
            <div className="flex items-center mb-2">
              <svg className="w-5 h-5 text-green-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="font-medium text-green-800">Application Tip</span>
            </div>
            <p className="text-sm text-green-700">Your profile matches 85% with Microsoft internship. Apply now!</p>
          </div>
          <div className="p-4 bg-purple-50 rounded-lg border-l-4 border-purple-400">
            <div className="flex items-center mb-2">
              <svg className="w-5 h-5 text-purple-600 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
              </svg>
              <span className="font-medium text-purple-800">Course Alert</span>
            </div>
            <p className="text-sm text-purple-700">New NPTEL course on Advanced ML starts next week</p>
          </div>
        </div>
      </div>

      {/* Recommended Companies Based on Skills */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-lg font-semibold text-gray-800">Recommended Companies</h3>
            <p className="text-sm text-gray-600">Based on your skill set analysis</p>
          </div>
          <button 
            onClick={() => navigate('/companies')}
            className="text-blue-600 hover:text-blue-700 text-sm font-medium"
          >
            View All →
          </button>
        </div>
        
        <div className="space-y-4">
          {filteredCompanies.map((company) => (
            <div 
              key={company.id}
              className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
              onClick={() => navigate('/companies')}
            >
              <div className="flex items-center space-x-4">
                <div className="w-12 h-12 bg-white rounded-lg shadow-sm flex items-center justify-center">
                  <img 
                    src={company.logo} 
                    alt={company.company_name}
                    className="w-8 h-8 object-contain"
                    onError={(e) => {
                      e.target.style.display = 'none'
                      e.target.nextSibling.style.display = 'flex'
                    }}
                  />
                  <div 
                    className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center text-blue-600 font-bold text-sm"
                    style={{ display: 'none' }}
                  >
                    {company.company_name.charAt(0)}
                  </div>
                </div>
                <div>
                  <h4 className="font-medium text-gray-900">{company.company_name}</h4>
                  <p className="text-sm text-gray-600">{company.industry} • {company.location}</p>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {company.internship_requirements.slice(0, 3).map((skill, index) => (
                      <span 
                        key={index}
                        className={`text-xs px-2 py-1 rounded-full ${
                          userSkills.some(userSkill => 
                            userSkill.toLowerCase().includes(skill.toLowerCase()) ||
                            skill.toLowerCase().includes(userSkill.toLowerCase())
                          ) 
                            ? 'bg-green-100 text-green-700' 
                            : 'bg-red-100 text-red-700'
                        }`}
                      >
                        {skill}
                      </span>
                    ))}
                    {company.internship_requirements.length > 3 && (
                      <span className="text-xs text-gray-500">
                        +{company.internship_requirements.length - 3} more
                      </span>
                    )}
                  </div>
                </div>
              </div>
              <div className="text-right">
                <div className={`text-lg font-bold ${
                  company.match_score >= 70 ? 'text-green-600' :
                  company.match_score >= 50 ? 'text-yellow-600' :
                  'text-red-600'
                }`}>
                  {company.match_score}%
                </div>
                <div className="text-xs text-gray-500">Match Score</div>
                <div className="mt-2">
                  <div className="w-16 bg-gray-200 rounded-full h-2">
                    <div 
                      className={`h-2 rounded-full ${
                        company.match_score >= 70 ? 'bg-green-500' :
                        company.match_score >= 50 ? 'bg-yellow-500' :
                        'bg-red-500'
                      }`}
                      style={{ width: `${company.match_score}%` }}
                    ></div>
                  </div>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Missing Skills Summary */}
        <div className="mt-6 p-4 bg-orange-50 border border-orange-200 rounded-lg">
          <h4 className="font-medium text-orange-900 mb-2">Skills to improve for better matches:</h4>
          <div className="flex flex-wrap gap-2">
            {getMissingSkills(userSkills).slice(0, 8).map((skill, index) => (
              <span 
                key={index}
                className="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded-full"
              >
                {skill}
              </span>
            ))}
          </div>
          <p className="text-xs text-orange-700 mt-2">
            Developing these skills could increase your match scores with top companies. 
            Focus on <strong>Prolog Programming</strong>, <strong>Deep Learning</strong>, and <strong>OOPS</strong> for immediate impact.
          </p>
        </div>
      </div>
    </div>
  )

  const OverviewTab = () => (
    <div className="space-y-6">
      {/* Government Style Welcome Section with Taj Mahal Background */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 overflow-hidden">
        <div 
          className="text-white px-8 py-8 relative"
          style={{
            backgroundImage: 'url(/assets/image_copy_3.png)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            backgroundRepeat: 'no-repeat'
          }}
        >
          {/* Overlay for better text readability */}
          <div className="absolute inset-0 bg-black/40"></div>
          <div className="absolute inset-0 bg-blue-900/20"></div>
          
          <div className="relative z-10">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-3xl font-bold mb-3 flex items-center drop-shadow-lg">
                  <span className="mr-4 text-4xl">🇮🇳</span>
                  Welcome back, {profile.firstName}!
                </h2>
                <p className="text-blue-100 mb-4 text-lg drop-shadow-md">
                  Ministry of Education - Student Internship Portal
                </p>
                <div className="text-sm text-blue-200 drop-shadow-sm">
                  Last login: {formatDate(new Date())} • Session ID: {user.id?.slice(-6)}
                </div>
              </div>
              <div className="hidden md:block">
                <div className="bg-white bg-opacity-20 backdrop-blur-sm rounded-lg p-6 text-center border border-white border-opacity-30 shadow-lg">
                  <div className="text-3xl font-bold mb-2 drop-shadow-lg">{profile.profileCompletion}%</div>
                  <div className="text-sm text-blue-100 drop-shadow-sm">Profile Complete</div>
                </div>
              </div>
            </div>
            
            {/* Additional welcome message with Indian context */}
            <div className="mt-6 bg-white bg-opacity-10 backdrop-blur-sm rounded-lg p-4 border border-white border-opacity-20">
              <p className="text-blue-100 text-sm drop-shadow-sm">
                <span className="font-semibold">भारत सरकार</span> • Empowering students through skill development and government internship opportunities across India's diverse ministries and departments.
              </p>
            </div>
          </div>
        </div>
        
        {/* Government Style Status Bar */}
        <div className="bg-gray-50 px-8 py-4 border-b border-gray-200">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="flex items-center space-x-3">
              <div className="bg-green-100 p-2 rounded-full">
                <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <div className="text-sm font-semibold text-gray-800">Profile Status</div>
                <div className="text-xs text-green-600">Verified & Active</div>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="bg-blue-100 p-2 rounded-full">
                <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
              </div>
              <div>
                <div className="text-sm font-semibold text-gray-800">Learning Track</div>
                <div className="text-xs text-blue-600">3 Courses Enrolled</div>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="bg-yellow-100 p-2 rounded-full">
                <svg className="w-4 h-4 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2-2v2m8 0V6a2 2 0 012 2v6a2 2 0 01-2 2H8a2 2 0 01-2-2V8a2 2 0 012-2V6" />
                </svg>
              </div>
              <div>
                <div className="text-sm font-semibold text-gray-800">Applications</div>
                <div className="text-xs text-yellow-600">5 Submitted</div>
              </div>
            </div>
            <div className="flex items-center space-x-3">
              <div className="bg-purple-100 p-2 rounded-full">
                <svg className="w-4 h-4 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <div>
                <div className="text-sm font-semibold text-gray-800">Achievements</div>
                <div className="text-xs text-purple-600">2 Unlocked</div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Government Style Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-4">
            <div className="bg-blue-50 p-3 rounded-lg border border-blue-100">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
              </svg>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-600 mb-1">Profile Completion</p>
              <p className="text-2xl font-bold text-gray-900 mb-2">{profile.profileCompletion}%</p>
              <div className="bg-gray-200 rounded-full h-2">
                <div className="bg-blue-600 h-2 rounded-full transition-all duration-500" style={{ width: `${profile.profileCompletion}%` }}></div>
              </div>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t border-gray-100">
            <span className="text-xs text-green-600 font-medium">↗ +5% this week</span>
          </div>
        </div>

        <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-4">
            <div className="bg-green-50 p-3 rounded-lg border border-green-100">
              <svg className="w-6 h-6 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
              </svg>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-600 mb-1">Skills Mastered</p>
              <p className="text-2xl font-bold text-gray-900 mb-2">{profile.skills?.length || 0}</p>
              <div className="flex space-x-1">
                {[1,2,3,4,5].map(i => (
                  <div key={i} className={`h-2 flex-1 rounded ${i <= (profile.skills?.length || 0) ? 'bg-green-500' : 'bg-gray-200'}`}></div>
                ))}
              </div>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t border-gray-100">
            <span className="text-xs text-green-600 font-medium">↗ +2 this month</span>
          </div>
        </div>

        <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-4">
            <div className="bg-purple-50 p-3 rounded-lg border border-purple-100">
              <svg className="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
              </svg>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-600 mb-1">Active Projects</p>
              <p className="text-2xl font-bold text-gray-900 mb-2">{profile.projects?.length || 0}</p>
              <p className="text-xs text-gray-500">Latest: ML Stock Predictor</p>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t border-gray-100">
            <span className="text-xs text-blue-600 font-medium">• 1 in progress</span>
          </div>
        </div>

        <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
          <div className="flex items-center space-x-4">
            <div className="bg-orange-50 p-3 rounded-lg border border-orange-100">
              <svg className="w-6 h-6 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2-2v2m8 0V6a2 2 0 012 2v6a2 2 0 01-2 2H8a2 2 0 01-2-2V8a2 2 0 012-2V6" />
              </svg>
            </div>
            <div className="flex-1">
              <p className="text-sm font-medium text-gray-600 mb-1">Applications</p>
              <p className="text-2xl font-bold text-gray-900 mb-2">5</p>
              <p className="text-xs text-gray-500">Response rate: 80%</p>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t border-gray-100">
            <span className="text-xs text-yellow-600 font-medium">• 2 pending review</span>
          </div>
        </div>
      </div>

      {/* Recent Activities & Quick Actions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Activities */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-gray-800">Recent Activities</h3>
            <button className="text-blue-600 text-sm hover:text-blue-800">View All</button>
          </div>
          <div className="space-y-4">
            <div className="flex items-start p-3 bg-green-50 rounded-lg border-l-4 border-green-400">
              <div className="bg-green-500 p-2 rounded-full">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-800">Google Internship Application Accepted</p>
                <p className="text-xs text-gray-500 mt-1">Congratulations! Next step: Technical interview</p>
                <p className="text-xs text-green-600 font-medium">2 hours ago</p>
              </div>
            </div>
            
            <div className="flex items-start p-3 bg-blue-50 rounded-lg border-l-4 border-blue-400">
              <div className="bg-blue-500 p-2 rounded-full">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.746 0 3.332.477 4.5 1.253v13C19.832 18.477 18.246 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" />
                </svg>
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-800">Deep Learning Course 85% Complete</p>
                <p className="text-xs text-gray-500 mt-1">NPTEL Course - Neural Networks module finished</p>
                <p className="text-xs text-blue-600 font-medium">1 day ago</p>
              </div>
            </div>
            
            <div className="flex items-start p-3 bg-purple-50 rounded-lg border-l-4 border-purple-400">
              <div className="bg-purple-500 p-2 rounded-full">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-800">Achievement Unlocked: Quick Learner</p>
                <p className="text-xs text-gray-500 mt-1">Completed 3 courses in 2 weeks</p>
                <p className="text-xs text-purple-600 font-medium">2 days ago</p>
              </div>
            </div>
            
            <div className="flex items-start p-3 bg-orange-50 rounded-lg border-l-4 border-orange-400">
              <div className="bg-orange-500 p-2 rounded-full">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 13.255A23.931 23.931 0 0112 15c-3.183 0-6.22-.62-9-1.745M16 6V4a2 2 0 00-2-2h-4a2 2 0 00-2-2v2m8 0V6a2 2 0 012 2v6a2 2 0 01-2 2H8a2 2 0 01-2-2V8a2 2 0 012-2V6" />
                </svg>
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-800">Applied to Microsoft Internship</p>
                <p className="text-xs text-gray-500 mt-1">Application submitted with updated portfolio</p>
                <p className="text-xs text-orange-600 font-medium">3 days ago</p>
              </div>
            </div>
            
            <div className="flex items-start p-3 bg-gray-50 rounded-lg border-l-4 border-gray-400">
              <div className="bg-gray-500 p-2 rounded-full">
                <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                </svg>
              </div>
              <div className="ml-3 flex-1">
                <p className="text-sm font-medium text-gray-800">Profile Completion Updated to 95%</p>
                <p className="text-xs text-gray-500 mt-1">Added GitHub portfolio links and certificates</p>
                <p className="text-xs text-gray-600 font-medium">5 days ago</p>
              </div>
            </div>
          </div>
        </div>

        {/* Government Style Quick Actions */}
        <div className="bg-white rounded-lg p-6 shadow-sm border border-gray-200">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-800">Student Services</h3>
            <span className="text-xs text-gray-500 bg-gray-100 px-3 py-1 rounded-full">Quick Access</span>
          </div>
          
          {/* Primary Government Actions */}
          <div className="space-y-4 mb-6">
            <button 
              onClick={() => navigate('/companies')}
              className="w-full p-4 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors shadow-sm border border-blue-600"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className="bg-white bg-opacity-20 p-2 rounded-lg mr-4">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
                    </svg>
                  </div>
                  <div className="text-left">
                    <p className="font-semibold">Government Departments</p>
                    <p className="text-xs text-blue-100">Apply for internships in central ministries</p>
                  </div>
                </div>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            </button>
            
            <button 
              onClick={() => {
                generateDemoRoadmap()
                navigate('/roadmap')
              }}
              className="w-full p-4 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors shadow-sm border border-green-600"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center">
                  <div className="bg-white bg-opacity-20 p-2 rounded-lg mr-4">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                    </svg>
                  </div>
                  <div className="text-left">
                    <p className="font-semibold">Learning Roadmap</p>
                    <p className="text-xs text-green-100">NPTEL/SWAYAM skill development courses</p>
                  </div>
                </div>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            </button>
            
            {/* Resume Builder Quick Action */}
            <button 
              onClick={() => setActiveTab('resume')}
              className="bg-gradient-to-r from-purple-600 to-purple-700 text-white rounded-lg p-4 hover:from-purple-700 hover:to-purple-800 transition-all transform hover:scale-[1.02] shadow-lg"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="bg-purple-500 bg-opacity-30 p-2 rounded-lg">
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <div className="text-left">
                    <p className="font-semibold">Resume Builder</p>
                    <p className="text-xs text-purple-100">Professional resume creation</p>
                  </div>
                </div>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
                </svg>
              </div>
            </button>
          </div>
          
          {/* Government Services Grid */}
          <div className="border-t border-gray-200 pt-6">
            <p className="text-sm font-medium text-gray-700 mb-4">Additional Services</p>
            <div className="grid grid-cols-2 gap-4">
              <button 
                onClick={() => setActiveTab('profile')}
                className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors text-center"
              >
                <div className="bg-blue-50 p-3 rounded-lg mx-auto mb-3 w-fit border border-blue-100">
                  <svg className="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-800">Student Profile</p>
                <p className="text-xs text-gray-500 mt-1">Manage information</p>
              </button>
              
              <button 
                onClick={() => navigate('/bot')}
                className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors text-center"
              >
                <div className="bg-orange-50 p-3 rounded-lg mx-auto mb-3 w-fit border border-orange-100">
                  <svg className="w-5 h-5 text-orange-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-800">Help & Support</p>
                <p className="text-xs text-gray-500 mt-1">Citizen assistance</p>
              </button>
              
              <button className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors text-center">
                <div className="bg-yellow-50 p-3 rounded-lg mx-auto mb-3 w-fit border border-yellow-100">
                  <svg className="w-5 h-5 text-yellow-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-800">Certificates</p>
                <p className="text-xs text-gray-500 mt-1">Download documents</p>
              </button>
              
              <button 
                onClick={() => setActiveTab('analytics')}
                className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors text-center"
              >
                <div className="bg-purple-50 p-3 rounded-lg mx-auto mb-3 w-fit border border-purple-100">
                  <svg className="w-5 h-5 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-800">Progress Report</p>
                <p className="text-xs text-gray-500 mt-1">View analytics</p>
              </button>
              
              <button 
                onClick={() => setActiveTab('resume')}
                className="p-4 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors text-center"
              >
                <div className="bg-indigo-50 p-3 rounded-lg mx-auto mb-3 w-fit border border-indigo-100">
                  <svg className="w-5 h-5 text-indigo-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <p className="text-sm font-medium text-gray-800">Resume Builder</p>
                <p className="text-xs text-gray-500 mt-1">Create professional resume</p>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )

  const ProfileTab = () => (
    <div className="space-y-6">
      {/* Profile Header */}
      <div className="bg-white rounded-xl p-8 shadow-sm border border-gray-100">
        <div className="flex items-center space-x-6">
          <div className="bg-blue-500 text-white rounded-full w-24 h-24 flex items-center justify-center text-2xl font-bold">
            {getInitials(profile.firstName, profile.lastName)}
          </div>
          <div className="flex-1">
            <h2 className="text-2xl font-bold text-gray-800">
              {profile.firstName} {profile.lastName}
            </h2>
            <p className="text-gray-600">{profile.education?.degree}</p>
            <p className="text-sm text-gray-500">{profile.education?.institution}</p>
            <div className="mt-2 flex items-center space-x-4">
              <span className="text-sm text-gray-500">
                📧 {profile.email}
              </span>
              <span className="text-sm text-gray-500">
                📱 {profile.phone}
              </span>
            </div>
          </div>
          <div className="text-right">
            <div className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-sm font-medium">
              {profile.profileCompletion}% Complete
            </div>
            <p className="text-xs text-gray-500 mt-1">Joined {formatDate(profile.joinDate)}</p>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Personal Information */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Personal Information</h3>
          <div className="space-y-3">
            <div>
              <label className="text-sm font-medium text-gray-500">Date of Birth</label>
              <p className="text-gray-800">{formatDate(profile.dateOfBirth)}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-500">Gender</label>
              <p className="text-gray-800">{profile.gender}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-500">Address</label>
              <p className="text-gray-800">
                {profile.address?.street}, {profile.address?.city}, {profile.address?.state} - {profile.address?.pincode}
              </p>
            </div>
          </div>
        </div>

        {/* Education */}
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Education</h3>
          <div className="space-y-3">
            <div>
              <label className="text-sm font-medium text-gray-500">Degree</label>
              <p className="text-gray-800">{profile.education?.degree}</p>
            </div>
            <div>
              <label className="text-sm font-medium text-gray-500">Institution</label>
              <p className="text-gray-800">{profile.education?.institution}</p>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-500">Year</label>
                <p className="text-gray-800">{profile.education?.year}</p>
              </div>
              <div>
                <label className="text-sm font-medium text-gray-500">CGPA</label>
                <p className="text-gray-800">{profile.education?.cgpa}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Skills */}
      <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">Skills</h3>
        <div className="flex flex-wrap gap-2">
          {profile.skills?.map((skill, index) => (
            <span
              key={index}
              className="bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm font-medium"
            >
              {skill}
            </span>
          ))}
        </div>
      </div>

      {/* Projects */}
      {profile.projects && profile.projects.length > 0 && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Projects</h3>
          <div className="space-y-4">
            {profile.projects.map((project, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4">
                <h4 className="font-semibold text-gray-800">{project.name}</h4>
                <p className="text-sm text-blue-600 mb-2">{project.tech}</p>
                <p className="text-gray-600 text-sm">{project.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Social Links */}
      {(profile.socialLinks?.linkedin || profile.socialLinks?.github || profile.socialLinks?.portfolio) && (
        <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-100">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">Social Links</h3>
          <div className="space-y-3">
            {profile.socialLinks?.linkedin && (
              <a
                href={profile.socialLinks.linkedin}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-3 text-blue-600 hover:text-blue-800"
              >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                </svg>
                <span>LinkedIn Profile</span>
              </a>
            )}
            {profile.socialLinks?.github && (
              <a
                href={profile.socialLinks.github}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-3 text-gray-800 hover:text-gray-600"
              >
                <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                  <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                </svg>
                <span>GitHub Profile</span>
              </a>
            )}
            {profile.socialLinks?.portfolio && (
              <a
                href={profile.socialLinks.portfolio}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center space-x-3 text-purple-600 hover:text-purple-800"
              >
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9v-9m0-9v9m0 9c-5 0-9-4-9-9s4-9 9-9" />
                </svg>
                <span>Portfolio Website</span>
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  )

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Government Style Header */}
      <div className="bg-white shadow-lg border-b-4 border-blue-600">
        {/* Top Banner */}
        <div 
          className="text-white py-2 relative"
          style={{
            background: 'linear-gradient(90deg, #FF9933 0%, #FFFFFF 50%, #138808 100%)'
          }}
        >
          <div className="absolute inset-0 bg-black/10"></div>
          <div className="relative z-10 text-center">
            <p className="text-sm font-medium text-gray-800">
              Government of India | भारत सरकार | Student Dashboard
            </p>
          </div>
        </div>
        
        {/* Main Header */}
        <div className="bg-white py-4">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center justify-between">
              {/* Government Logo and Title */}
              <div className="flex items-center space-x-4">
                <img src="/assets/logo.png" alt="Government Logo" className="h-12 w-12" />
                <div>
                  <h1 className="text-xl font-bold mb-1 text-gray-800">
                    InternSathi Student Portal
                  </h1>
                  <p className="text-sm text-gray-600">Ministry of Education, Government of India</p>
                </div>
              </div>

              {/* Navigation */}
              <div className="hidden md:flex items-center space-x-8">
                <button
                  onClick={() => navigate('/')}
                  className="text-gray-700 hover:text-blue-600 font-medium transition-colors"
                >
                  Home
                </button>
                <button
                  onClick={() => navigate('/companies')}
                  className="text-gray-700 hover:text-blue-600 font-medium transition-colors"
                >
                  Departments
                </button>
                <button
                  onClick={() => navigate('/roadmap')}
                  className="text-gray-700 hover:text-blue-600 font-medium transition-colors"
                >
                  Learning Path
                </button>
                <button
                  onClick={() => navigate('/bot')}
                  className="text-gray-700 hover:text-blue-600 font-medium transition-colors"
                >
                  Support
                </button>
              </div>

              {/* User Profile */}
              <div className="flex items-center space-x-4">
                <div className="flex items-center space-x-3 bg-blue-50 px-4 py-2 rounded-lg">
                  <div className="bg-blue-600 text-white rounded-full w-10 h-10 flex items-center justify-center text-sm font-bold">
                    {getInitials(profile.firstName, profile.lastName)}
                  </div>
                  <div className="hidden md:block">
                    <div className="text-sm font-semibold text-gray-800">
                      {profile.firstName} {profile.lastName}
                    </div>
                    <div className="text-xs text-gray-600">Student ID: ST{user.id}</div>
                  </div>
                </div>
                <button
                  onClick={handleLogout}
                  className="text-gray-500 hover:text-red-600 transition-colors"
                  title="Logout"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Government Style Breadcrumb */}
        <div className="mb-6">
          <nav className="flex" aria-label="Breadcrumb">
            <ol className="flex items-center space-x-2">
              <li>
                <span className="text-gray-500 text-sm">Home</span>
              </li>
              <li>
                <svg className="w-4 h-4 text-gray-400" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M7.293 14.707a1 1 0 010-1.414L10.586 10 7.293 6.707a1 1 0 011.414-1.414l4 4a1 1 0 010 1.414l-4 4a1 1 0 01-1.414 0z" clipRule="evenodd" />
                </svg>
              </li>
              <li>
                <span className="text-blue-600 text-sm font-medium">Student Dashboard</span>
              </li>
            </ol>
          </nav>
        </div>

        {/* Government Style Tab Navigation */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 mb-8">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8 px-6" aria-label="Tabs">
              <button
                onClick={() => setActiveTab('overview')}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === 'overview'
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  <span>Dashboard Overview</span>
                </div>
              </button>
              <button
                onClick={() => setActiveTab('profile')}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === 'profile'
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" />
                  </svg>
                  <span>Student Profile</span>
                </div>
              </button>
              <button
                onClick={() => setActiveTab('analytics')}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === 'analytics'
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  <span>Progress Analytics</span>
                </div>
              </button>
              <button
                onClick={() => setActiveTab('resume')}
                className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                  activeTab === 'resume'
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <div className="flex items-center space-x-2">
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  <span>Resume Builder</span>
                </div>
              </button>
            </nav>
          </div>
        </div>

        {/* Tab Content */}
        {activeTab === 'overview' && <OverviewTab />}
        {activeTab === 'profile' && <ProfileTab />}
        {activeTab === 'analytics' && (
          <AnalyticsTab />
        )}
        {activeTab === 'resume' && <ResumeBuilder />}
      </div>
    </div>
  )
}

export default StudentDashboard
