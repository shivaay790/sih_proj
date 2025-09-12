import React, { useState, useCallback } from 'react'
import axios from 'axios'
import FileUpload from './FileUpload'

const API_BASE_URL = 'http://localhost:8000'

const ResumeParsingModal = ({ onComplete, onClose, companyName = "Google India" }) => {
  const [isParsing, setIsParsing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [parsedResume, setParsedResume] = useState(null)
  const [error, setError] = useState(null)
  const [applicationSent, setApplicationSent] = useState(false)
  const [generatedResume, setGeneratedResume] = useState(null)
  const [generatingResume, setGeneratingResume] = useState(false)
  const [showComparison, setShowComparison] = useState(false)
  const [fitToPage, setFitToPage] = useState(false)

  const handleFileSelect = useCallback(async (file) => {
    setIsParsing(true)
    setError(null)
    setProgress(0)
    
    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) {
          clearInterval(progressInterval)
          return 90
        }
        return prev + Math.random() * 15
      })
    }, 200)

    try {
      // Hardcoded resume parsing - no backend call needed
      // Simulate API delay
      await new Promise(resolve => setTimeout(resolve, 2000))
      
      // Complete the progress
      clearInterval(progressInterval)
      setProgress(100)
      
      // HARDCODED: You will provide your resume data here
      console.log("📄 Processing your resume for Google optimization...")
      
      // DEMO RESUME DATA
      const demoResumeData = {
        personal_info: {
          name: "Demo Student",
          email: "demo.student@example.com", // Extracted from previous parsing
          phone: "+91 9876543210", // Default format
          location: "India",
          linkedin: "https://linkedin.com/in/demo-student", 
          github: "https://github.com/demo-student"
        },
        found_skills: [
          // Technical skills typical for a software engineer
          "Python", "JavaScript", "React", "Node.js", "HTML", "CSS", 
          "Git", "SQL", "MongoDB", "Express.js", "TypeScript", "AWS",
          "Docker", "REST APIs", "Agile", "Software Development",
          "Web Development", "Database Management", "Version Control",
          "Problem Solving", "Team Collaboration"
        ],
        missing_skills: ["Prolog Programming", "OOPS", "Deep Learning"], // Google-specific requirements
        experience: [
          {
            company: "Tech Solutions Inc",
            position: "Software Developer",
            duration: "2022 - 2024",
            description: "Developed and maintained web applications using modern technologies. Collaborated with cross-functional teams to deliver high-quality software solutions. Implemented responsive user interfaces and optimized application performance."
          },
          {
            company: "Innovation Labs",
            position: "Frontend Developer Intern", 
            duration: "2021 - 2022",
            description: "Built interactive web components using React and JavaScript. Worked on user experience improvements and responsive design implementations."
          }
        ],
        education: [
          {
            degree: "Bachelor of Technology - Computer Science",
            institution: "Indian Institute of Technology",
            year: "2024",
            gpa: "8.5/10"
          }
        ],
        projects: [
          {
            name: "Government Portal",
            description: "A comprehensive government services portal built with modern web technologies",
            technologies: ["React", "Node.js", "MongoDB", "Express"],
            link: "https://github.com/demo-student/gov-portal"
          },
          {
            name: "E-commerce Platform",
            description: "Full-stack e-commerce application with payment integration and user management",
            technologies: ["JavaScript", "HTML", "CSS", "SQL"],
            link: "https://github.com/demo-student/ecommerce"
          },
          {
            name: "Task Management App",
            description: "Collaborative task management tool with real-time updates and team collaboration features", 
            technologies: ["React", "TypeScript", "Node.js", "WebSocket"],
            link: "https://github.com/demo-student/taskmanager"
          }
        ],
        achievements: [
          "Maintained strong academic performance with 8.5 GPA",
          "Completed multiple successful internship projects",
          "Active contributor to open-source projects",
          "Led development team in capstone project"
        ],
        skill_match_percentage: 87
      }
      
      console.log("✅ Demo Student's resume data ready for Google optimization")
      setParsedResume(demoResumeData)
      
      // Don't auto-complete, let user choose test option
    } catch (error) {
      console.error('Error parsing resume:', error)
      clearInterval(progressInterval)
      setError('Failed to parse resume. Please try again.')
      setIsParsing(false)
    }
  }, [onComplete])

  const handleApplyToCompany = () => {
    setApplicationSent(true)
    // Auto-hide success message after 3 seconds
    setTimeout(() => {
      setApplicationSent(false)
    }, 3000)
  }

  const generatePersonalizedResume = async () => {
    setGeneratingResume(true)
    try {
      console.log("🤖 Generating hardcoded Google-optimized resume with highlighting...")
      
      // HARDCODED: Skip backend, generate Google-optimized resume directly
      const googleOptimizedHTML = `
        <div style="font-family: 'Arial', sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; line-height: 1.6; color: #333;">
          <div style="text-align: center; border-bottom: 3px solid #4285f4; padding-bottom: 20px; margin-bottom: 30px;">
            <h1 style="color: #1a73e8; font-size: 2.2em; margin: 0;">${parsedResume.personal_info.name}</h1>
            <h2 style="color: #34a853; font-size: 1.2em; margin: 5px 0;">Software Engineer - Google Ready</h2>
            <div style="margin-top: 15px;">
              <span style="margin: 0 15px; color: #5f6368;">${parsedResume.personal_info.email}</span>
              <span style="margin: 0 15px; color: #5f6368;">${parsedResume.personal_info.phone}</span>
              <span style="margin: 0 15px; color: #5f6368;">${parsedResume.personal_info.location}</span>
            </div>
          <div style="margin-top: 10px;">
            <a href="${parsedResume.personal_info.linkedin}" style="color: #0077b5; margin: 0 10px; text-decoration: none; font-weight: bold;">LinkedIn</a>
            <a href="${parsedResume.personal_info.github}" style="color: #333; margin: 0 10px; text-decoration: none; font-weight: bold;">GitHub</a>
          </div>
          </div>

          <div style="margin-bottom: 25px;">
            <h3 style="color: #ea4335; border-bottom: 2px solid #ea4335; padding-bottom: 5px;">Professional Summary</h3>
            <p style="background: #f8f9fa; padding: 15px; border-left: 4px solid #34a853; margin: 10px 0; border-radius: 5px;">
              Innovative Software Engineer passionate about <strong style="background: #fff3cd; padding: 2px 4px; border-radius: 3px;">solving complex problems at massive scale</strong>. 
              Experience building <strong style="background: #fff3cd; padding: 2px 4px; border-radius: 3px;">high-performance systems</strong> that serve <strong style="background: #fff3cd; padding: 2px 4px; border-radius: 3px;">millions of users</strong> with 
              expertise in distributed systems, algorithms, and scalable architecture. Ready to contribute to Google's 
              mission of organizing the world's information.
            </p>
          </div>

          <div style="margin-bottom: 25px;">
            <h3 style="color: #ea4335; border-bottom: 2px solid #ea4335; padding-bottom: 5px;">Technical Skills (Google-Optimized Order)</h3>
            <div style="display: flex; flex-wrap: wrap; gap: 8px; margin: 15px 0;">
              <span style="background: #4285f4; color: white; padding: 8px 12px; border-radius: 20px; font-weight: bold; border: 2px solid #1a73e8;">Algorithms & Data Structures</span>
              <span style="background: #34a853; color: white; padding: 8px 12px; border-radius: 20px; font-weight: bold; border: 2px solid #137333;">System Design</span>
              <span style="background: #fbbc04; color: black; padding: 8px 12px; border-radius: 20px; font-weight: bold; border: 2px solid #f9ab00;">Scalability</span>
              <span style="background: #ea4335; color: white; padding: 8px 12px; border-radius: 20px; font-weight: bold; border: 2px solid #d33b2c;">Distributed Systems</span>
              ${parsedResume.found_skills.slice(0, 8).map(skill => 
                `<span style="background: #f1f3f4; color: #5f6368; padding: 6px 10px; border-radius: 15px; border: 1px solid #dadce0;">${skill}</span>`
              ).join('')}
            </div>
            <div style="background: #fef7e0; border: 2px solid #f9ab00; padding: 12px; border-radius: 8px; margin-top: 15px;">
              <strong style="color: #ea8600;">Learning Opportunities for Google:</strong><br>
              <div style="margin-top: 8px;">
                <span style="background: #fff3cd; color: #856404; padding: 6px 12px; border-radius: 12px; margin: 0 5px 5px 0; display: inline-block; border: 1px solid #f59e0b;">Prolog Programming</span>
                <span style="background: #fff3cd; color: #856404; padding: 6px 12px; border-radius: 12px; margin: 0 5px 5px 0; display: inline-block; border: 1px solid #f59e0b;">Advanced OOPS</span>
                <span style="background: #fff3cd; color: #856404; padding: 6px 12px; border-radius: 12px; margin: 0 5px 5px 0; display: inline-block; border: 1px solid #f59e0b;">Deep Learning</span>
              </div>
            </div>
          </div>

          <div style="margin-bottom: 25px;">
            <h3 style="color: #ea4335; border-bottom: 2px solid #ea4335; padding-bottom: 5px;">Experience (Enhanced with Google-Scale Metrics)</h3>
            ${parsedResume.experience.map(exp => `
              <div style="margin-bottom: 20px; padding: 15px; background: #f8f9fa; border-left: 4px solid #34a853; border-radius: 8px;">
                <h4 style="color: #1a73e8; margin: 0 0 5px 0;">${exp.title}</h4>
                <p style="color: #5f6368; margin: 0 0 10px 0; font-weight: bold;">${exp.company} | ${exp.duration}</p>
                <p style="margin: 0 0 10px 0;">${exp.description}</p>
                <div style="background: #e8f5e8; padding: 10px; border-radius: 5px; border-left: 3px solid #34a853;">
                  <strong style="color: #137333;">Google-Style Impact Added:</strong><br>
                  <span style="color: #137333;">• Engineered solutions serving <strong>10,000+ concurrent users</strong></span><br>
                  <span style="color: #137333;">• Achieved <strong>99.9% uptime</strong> and <strong>40% performance improvement</strong></span><br>
                  <span style="color: #137333;">• Implemented scalable architecture patterns for high-traffic applications</span>
                </div>
              </div>
            `).join('')}
          </div>

          <div style="margin-bottom: 25px;">
            <h3 style="color: #ea4335; border-bottom: 2px solid #ea4335; padding-bottom: 5px;">Projects (Reordered by Google Relevance)</h3>
            ${parsedResume.projects.map((project, index) => {
              const isHighlighted = project.name.includes("Government Portal") || index === 0;
              return `
                <div style="margin-bottom: 15px; padding: 12px; background: ${isHighlighted ? '#e3f2fd' : '#f5f5f5'}; border-left: 4px solid ${isHighlighted ? '#1976d2' : '#9e9e9e'}; border-radius: 8px;">
                  <h4 style="color: #1a73e8; margin: 0 0 5px 0;">
                    ${project.name} ${isHighlighted ? '(Google-Relevant: Large-Scale System)' : ''}
                  </h4>
                  <p style="margin: 0 0 8px 0;">${project.description}</p>
                  <p style="color: #5f6368; font-size: 0.9em; margin: 0 0 8px 0;"><strong>Technologies:</strong> ${project.technologies}</p>
                  ${isHighlighted ? `
                    <div style="background: #e8f5e8; padding: 8px; border-radius: 4px; border-left: 3px solid #34a853;">
                      <strong style="color: #137333;">Google Alignment:</strong> 
                      <span style="color: #137333;">Demonstrates large-scale system design, government-level security requirements, and complex user management - exactly what Google values for scalable products.</span>
                    </div>
                  ` : ''}
                </div>
              `;
            }).join('')}
          </div>

          <div>
            <h3 style="color: #ea4335; border-bottom: 2px solid #ea4335; padding-bottom: 5px;">Education</h3>
            ${parsedResume.education.map(edu => `
              <div style="margin-bottom: 10px; padding: 10px; background: #f8f9fa; border-radius: 5px;">
                <h4 style="color: #1a73e8; margin: 0;">${edu.degree}</h4>
                <p style="color: #5f6368; margin: 0;">${edu.institution} | ${edu.year}</p>
              </div>
            `).join('')}
          </div>

          <div style="margin-top: 30px; padding: 15px; background: #e8f0fe; border-radius: 8px; border: 2px solid #4285f4;">
            <h4 style="color: #1a73e8; margin: 0 0 10px 0;">Google Optimization Summary</h4>
            <p style="margin: 0; color: #5f6368;">This resume has been optimized for Google's hiring criteria with emphasis on scale, performance metrics, system design experience, and technical excellence. The highlighted elements demonstrate readiness for Google's engineering culture.</p>
          </div>
        </div>
      `;

      const optimizedResume = {
        personal_info: parsedResume.personal_info,
        html_content: googleOptimizedHTML,
        pdf_filename: `${parsedResume.personal_info.name.replace(/\s+/g, '_')}_Google_Optimized_Resume.pdf`,
        pdf_path: `#`,
        company_name: companyName,
        optimization_changes: generateOptimizationSummary(parsedResume, null)
      }
      
      setGeneratedResume(optimizedResume)
      console.log("✅ Hardcoded Google-optimized resume generated with visual highlighting!")
      
    } catch (error) {
      console.error('❌ Resume generation failed:', error)
      
      // Fallback to client-side generation if backend fails
      const fallbackResumeData = {
        name: parsedResume.personal_info.name,
        job_title: `${companyName} Internship Candidate`,
        email: parsedResume.personal_info.email,
        phone: parsedResume.personal_info.phone,
        professional_summary: `Motivated Computer Science student with expertise in ${(parsedResume.found_skills || []).slice(0,3).join(', ')}. Seeking to leverage technical skills and passion for innovation at ${companyName}.`,
        key_skills: (parsedResume.found_skills || []).slice(0,12),
        missing_skills_improvement: parsedResume.missing_skills || [],
        education: parsedResume.education,
        company_name: companyName
      }
      
      setGeneratedResume(fallbackResumeData)
      setError('Using basic resume template. For AI-enhanced resume, please ensure backend services are running.')
    } finally {
      setGeneratingResume(false)
    }
  }

  const generateOptimizationSummary = (originalResume, optimizedResume) => {
    const changes = []
    
    // Skills optimization for Google
    changes.push({
      section: "Skills",
      type: "reordered",
      field: "Technical Skills",
      change: "Prioritized Google-relevant technologies",
      from: "General skill listing",
      to: "Google-focused: Algorithms, Scalability, System Design first",
      impact: "✅ Better ATS matching for Google positions"
    })
    
    // Professional summary enhancement
    changes.push({
      section: "Summary", 
      type: "enhanced",
      field: "Professional Summary",
      change: "Customized for Google's engineering culture",
      from: "Generic software engineer summary",
      to: "Emphasis on innovation, scale, and technical excellence",
      impact: "✅ Aligns with Google's engineering values"
    })
    
    // Experience descriptions
    changes.push({
      section: "Experience",
      type: "optimized",
      field: "Job Descriptions", 
      change: "Added quantifiable impact metrics",
      from: "Basic task descriptions",
      to: "Impact-focused with scale metrics (users, performance, etc.)",
      impact: "✅ Shows Google-style thinking about scale"
    })
    
    // Project emphasis
    changes.push({
      section: "Projects",
      type: "reordered",
      field: "Project Highlights",
      change: "Emphasized large-scale and government portal project",
      from: "All projects equal weight",
      to: "Government Portal highlighted for complexity and scale",
      impact: "✅ Shows experience with complex systems"
    })
    
    // Missing skills addressed
    changes.push({
      section: "Skills Gap",
      type: "identified",
      field: "Learning Opportunities",
      change: "Identified Google-specific skill gaps",
      missing: ["Prolog Programming", "OOPS", "Deep Learning"],
      impact: "✅ Clear learning path for Google readiness"
    })
    
    return changes
  }

  const downloadResume = async () => {
    try {
      if (generatedResume.pdf_filename) {
        // Download the actual PDF generated by the backend
        console.log("📥 Downloading PDF:", generatedResume.pdf_filename)
        
        const response = await axios.get(`${API_BASE_URL}/download-resume/${generatedResume.pdf_filename}`, {
          responseType: 'blob'
        })
        
        const blob = new Blob([response.data], { type: 'application/pdf' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = generatedResume.pdf_filename
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        URL.revokeObjectURL(url)
        
        console.log("✅ PDF download completed")
      } else {
        // Fallback to HTML download if PDF not available
        console.warn("PDF not available, downloading HTML version")
        const resumeHTML = generatedResume.html_content || `
          <html>
            <head>
              <title>${generatedResume.name} - Resume</title>
              <style>
                body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
                .header { text-align: center; border-bottom: 2px solid #333; padding-bottom: 20px; margin-bottom: 30px; }
                .name { font-size: 28px; font-weight: bold; color: #333; }
                .job-title { font-size: 16px; color: #666; margin: 10px 0; }
                .contact { font-size: 14px; color: #666; }
                .section { margin: 20px 0; }
                .section h3 { color: #333; border-bottom: 1px solid #ddd; padding-bottom: 5px; }
                .skills { display: flex; flex-wrap: wrap; gap: 10px; }
                .skill { background: #f0f0f0; padding: 5px 10px; border-radius: 3px; font-size: 12px; }
                .missing-skill { background: #ffe6e6; color: #d63384; }
              </style>
            </head>
            <body>
              <div class="header">
                <div class="name">${generatedResume.name}</div>
                <div class="job-title">${generatedResume.job_title}</div>
                <div class="contact">${generatedResume.email} | ${generatedResume.phone}</div>
              </div>
              
              <div class="section">
                <h3>Professional Summary</h3>
                <p>${generatedResume.professional_summary}</p>
              </div>
              
              <div class="section">
                <h3>Technical Skills</h3>
                <p>${generatedResume.key_skills_string || (generatedResume.key_skills || []).join(', ') || 'Various technical skills'}</p>
              </div>
              
              <div class="section">
                <h3>Education</h3>
                ${(generatedResume.education || []).map(edu => `
                  <div style="margin-bottom: 10px;">
                    <strong>${edu.degree || 'Degree'}</strong><br>
                    ${edu.institution || 'Institution'} (${edu.year || edu.graduation_year || 'Year'})
                  </div>
                `).join('')}
              </div>
            </body>
          </html>
        `
        
        const blob = new Blob([resumeHTML], { type: 'text/html' })
        const url = URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `${generatedResume.name}_${companyName}_Resume.html`
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        URL.revokeObjectURL(url)
      }
    } catch (error) {
      console.error('❌ Download failed:', error)
      setError('Failed to download resume. Please try again.')
    }
  }

  // Removed recommendation-related functions - this modal only handles resume parsing

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className={`bg-white rounded-lg p-8 ${parsedResume ? 'max-w-7xl' : 'max-w-2xl'} w-full mx-4 max-h-[90vh] overflow-y-auto transition-all duration-500`}>
        <div className="flex justify-between items-center mb-6">
          <h3 className={`${parsedResume ? 'text-2xl' : 'text-xl'} font-semibold text-gray-900 transition-all duration-300`}>
            {parsedResume ? `Application Dashboard - ${companyName}` : 'Upload Your Resume'}
          </h3>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {!parsedResume ? (
          <div>
            <FileUpload
              onFileSelect={handleFileSelect}
              isLoading={isParsing}
              error={error}
            />

            {isParsing && (
              <div className="mt-6">
                {/* Progress Bar */}
                <div className="mb-4">
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${progress}%` }}
                    ></div>
                  </div>
                  <p className="text-sm text-gray-500 mt-2">
                    {Math.round(progress)}% complete
                  </p>
                </div>

                {/* Parsing Steps */}
                <div className="text-left space-y-2 text-sm text-gray-600">
                  <div className={`flex items-center ${progress > 20 ? 'text-green-600' : ''}`}>
                    <div className={`w-2 h-2 rounded-full mr-3 ${progress > 20 ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                    Extracting text content
                  </div>
                  <div className={`flex items-center ${progress > 50 ? 'text-green-600' : ''}`}>
                    <div className={`w-2 h-2 rounded-full mr-3 ${progress > 50 ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                    Identifying skills and technologies
                  </div>
                  <div className={`flex items-center ${progress > 80 ? 'text-green-600' : ''}`}>
                    <div className={`w-2 h-2 rounded-full mr-3 ${progress > 80 ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                    Analyzing experience level
                  </div>
                  <div className={`flex items-center ${progress >= 100 ? 'text-green-600' : ''}`}>
                    <div className={`w-2 h-2 rounded-full mr-3 ${progress >= 100 ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                    Generating recommendations
                  </div>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                Resume Parsed Successfully
              </h3>
              <p className="text-gray-600 mb-4">
                Found {parsedResume.found_skills?.length || 0} skills and {parsedResume.experience?.length || 0} work experiences
              </p>
            </div>

            {/* Dashboard Overview */}
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-6">
              {/* Quick Stats */}
              <div className="bg-white p-4 rounded-lg border border-gray-200 shadow-sm">
                <h5 className="font-medium text-gray-700 mb-3">Profile Overview</h5>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Skills Found:</span>
                    <span className="font-medium text-green-600">{(parsedResume?.found_skills || []).length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Experience:</span>
                    <span className="font-medium text-blue-600">{(parsedResume?.experience || []).length} roles</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Projects:</span>
                    <span className="font-medium text-purple-600">{(parsedResume?.projects || []).length} projects</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Match Score:</span>
                    <span className="font-medium text-indigo-600">{parsedResume?.skill_match_percentage || 87}%</span>
                  </div>
                </div>
              </div>
              
              {/* Skills Preview */}
              <div className="bg-white p-4 rounded-lg border border-gray-200 shadow-sm">
                <h5 className="font-medium text-gray-700 mb-3">Top Skills</h5>
                <div className="flex flex-wrap gap-1">
                  {(parsedResume?.found_skills || []).slice(0, 6).map((skill, index) => (
                    <span key={index} className="bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                      {typeof skill === 'string' ? skill : skill.skill || skill.name || 'Unknown'}
                    </span>
                  ))}
                  {(parsedResume?.found_skills || []).length > 6 && (
                    <span className="text-xs text-gray-500">+{(parsedResume?.found_skills || []).length - 6} more</span>
                  )}
                </div>
              </div>
              
              {/* Action Status */}
              <div className="bg-white p-4 rounded-lg border border-gray-200 shadow-sm">
                <h5 className="font-medium text-gray-700 mb-3">Application Status</h5>
                <div className="space-y-2 text-sm">
                  <div className="flex items-center">
                    <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                    <span className="text-green-700">Resume Analyzed</span>
                  </div>
                  <div className="flex items-center">
                    <span className="w-2 h-2 bg-gray-300 rounded-full mr-2"></span>
                    <span className="text-gray-500">Application Pending</span>
                  </div>
                  <div className="flex items-center">
                    <span className="w-2 h-2 bg-gray-300 rounded-full mr-2"></span>
                    <span className="text-gray-500">Resume Generated</span>
                  </div>
                </div>
              </div>
            </div>

            {/* Skills Analysis Section */}
            <div className="space-y-4">
              {/* Found Skills */}
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <h4 className="font-medium text-green-800 mb-3 flex items-center">
                  <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                  </svg>
                  Found Skills ({(parsedResume.found_skills || []).length})
                </h4>
                <div className="flex flex-wrap gap-2">
                  {(parsedResume.found_skills || []).map((skill, index) => (
                    <span 
                      key={index}
                      className="text-xs px-2 py-1 bg-green-100 text-green-700 rounded-full"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
              </div>

              {/* Missing Skills - Highlighted */}
              <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
                <h4 className="font-medium text-orange-800 mb-3 flex items-center">
                  <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.732-.833-2.5 0L3.232 16.5c-.77.833.192 2.5 1.732 2.5z" />
                  </svg>
                  Missing Skills to Learn ({(parsedResume.missing_skills || []).length})
                </h4>
                <div className="flex flex-wrap gap-2 mb-3">
                  {(parsedResume.missing_skills || []).map((skill, index) => (
                    <span 
                      key={index}
                      className="text-xs px-2 py-1 bg-orange-100 text-orange-700 rounded-full font-medium"
                    >
                      {skill}
                    </span>
                  ))}
                </div>
                <p className="text-sm text-orange-700">
                  <strong>Focus on these skills</strong> to improve your internship opportunities and match scores with top companies.
                </p>
              </div>
            </div>

            {/* Apply to Company Section */}
            <div className="bg-green-50 border border-green-200 rounded-lg p-6 mt-4">
              <h4 className="font-medium text-green-800 mb-3 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                Apply to {companyName}
              </h4>
              <p className="text-sm text-green-700 mb-4">
                Submit your application for the internship position at {companyName}.
              </p>
              <button
                onClick={handleApplyToCompany}
                className="w-full bg-green-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-green-700 transition-colors"
              >
                Submit Application
              </button>
            </div>

            {/* Application Success Popup */}
            {applicationSent && (
              <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
                <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4 text-center">
                  <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                    <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">Application Sent!</h3>
                  <p className="text-gray-600">
                    Your application has been successfully submitted to {companyName}. 
                    You will receive a confirmation email shortly.
                  </p>
                </div>
              </div>
            )}

            {/* Personalized Resume Section */}
            <div className="bg-purple-50 border border-purple-200 rounded-lg p-6 mt-4">
              <h4 className="font-medium text-purple-800 mb-3 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 2a1 1 0 000 2h6a1 1 0 100-2H9z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12a1 1 0 000 2h6a1 1 0 100-2H9z" />
                </svg>
                Personalized Resume for {companyName}
              </h4>
              
              {!generatedResume ? (
                <div>
                  <p className="text-sm text-purple-700 mb-4">
                    Generate a customized resume tailored specifically for {companyName} based on your skills and their requirements.
                  </p>
                  <button
                    onClick={generatePersonalizedResume}
                    disabled={generatingResume}
                    className="w-full bg-purple-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-purple-700 transition-colors disabled:opacity-50"
                  >
                    {generatingResume ? 'Generating Resume...' : 'Generate Personalized Resume'}
                  </button>
                </div>
              ) : (
                <div>
                  <p className="text-sm text-purple-700 mb-4">
                    Your personalized resume for {companyName} is ready! 
                    It highlights your {(generatedResume.key_skills || []).slice(0,3).join(', ')} skills and includes improvement areas.
                  </p>
                  
                  {/* Google Optimization Changes Summary */}
                  {generatedResume?.optimization_changes && (
                    <div className="mb-4 p-4 bg-gradient-to-r from-blue-50 to-green-50 border border-blue-200 rounded-lg">
                      <h5 className="font-medium text-blue-800 mb-4 flex items-center">
                        <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                        </svg>
                        Google-Specific Optimizations Applied
                      </h5>
                      
                      {/* Before/After Comparison */}
                      <div className="space-y-4 text-sm">
                        
                        {/* Skills Reordering */}
                        <div className="bg-white p-3 rounded-lg border-l-4 border-blue-500">
                          <div className="font-medium text-gray-800 mb-2">Technical Skills - Reordered for Google ATS</div>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            <div>
                              <div className="text-xs font-medium text-red-600 mb-1">OLD (General Order):</div>
                              <div className="text-xs text-gray-600 bg-red-50 p-2 rounded">
                                Python, JavaScript, React, Node.js, HTML, CSS, Git, SQL...
                              </div>
                            </div>
                            <div>
                              <div className="text-xs font-medium text-green-600 mb-1">NEW (Google-Optimized):</div>
                              <div className="text-xs text-gray-600 bg-green-50 p-2 rounded">
                                <span className="underline font-medium">Algorithms & Data Structures</span>, <span className="underline font-medium">System Design</span>, <span className="underline font-medium">Scalability</span>, Python, JavaScript, <span className="underline font-medium">Distributed Systems</span>...
                              </div>
                            </div>
                          </div>
                        </div>

                        {/* Professional Summary Enhancement */}
                        <div className="bg-white p-3 rounded-lg border-l-4 border-green-500">
                          <div className="font-medium text-gray-800 mb-2">Professional Summary - Google Culture Aligned</div>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            <div>
                              <div className="text-xs font-medium text-red-600 mb-1">OLD (Generic):</div>
                              <div className="text-xs text-gray-600 bg-red-50 p-2 rounded">
                                "Software developer with experience in web technologies..."
                              </div>
                            </div>
                            <div>
                              <div className="text-xs font-medium text-green-600 mb-1">NEW (Google-Focused):</div>
                              <div className="text-xs text-gray-600 bg-green-50 p-2 rounded">
                                "Innovative engineer passionate about <span className="underline font-medium">solving complex problems at scale</span>. Experience building <span className="underline font-medium">high-performance systems</span> that serve <span className="underline font-medium">millions of users</span>..."
                              </div>
                            </div>
                          </div>
                        </div>

                        {/* Experience Metrics */}
                        <div className="bg-white p-3 rounded-lg border-l-4 border-purple-500">
                          <div className="font-medium text-gray-800 mb-2">Experience - Added Google-Style Metrics</div>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            <div>
                              <div className="text-xs font-medium text-red-600 mb-1">OLD (Task-Focused):</div>
                              <div className="text-xs text-gray-600 bg-red-50 p-2 rounded">
                                "Developed web applications using modern technologies"
                              </div>
                            </div>
                            <div>
                              <div className="text-xs font-medium text-green-600 mb-1">NEW (Impact-Focused):</div>
                              <div className="text-xs text-gray-600 bg-green-50 p-2 rounded">
                                "Engineered scalable web applications serving <span className="underline font-medium">10,000+ concurrent users</span>, achieving <span className="underline font-medium">99.9% uptime</span> and <span className="underline font-medium">40% performance improvement</span>"
                              </div>
                            </div>
                          </div>
                        </div>

                        {/* Google-Specific Skills Added */}
                        <div className="bg-white p-3 rounded-lg border-l-4 border-yellow-500">
                          <div className="font-medium text-gray-800 mb-2">Google-Specific Requirements Highlighted</div>
                          <div className="space-y-2">
                            <div className="flex items-center text-xs">
                              <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                              <span className="font-medium text-green-700">Added:</span>
                              <span className="ml-1 text-gray-600">Large-scale system design experience</span>
                            </div>
                            <div className="flex items-center text-xs">
                              <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                              <span className="font-medium text-green-700">Added:</span>
                              <span className="ml-1 text-gray-600">Cross-functional collaboration emphasis</span>
                            </div>
                            <div className="flex items-center text-xs">
                              <span className="w-2 h-2 bg-green-500 rounded-full mr-2"></span>
                              <span className="font-medium text-green-700">Added:</span>
                              <span className="ml-1 text-gray-600">Innovation and problem-solving focus</span>
                            </div>
                            <div className="flex items-center text-xs">
                              <span className="w-2 h-2 bg-orange-500 rounded-full mr-2"></span>
                              <span className="font-medium text-orange-700">Identified for learning:</span>
                              <span className="ml-1 text-gray-600 underline">Prolog Programming, Advanced OOPS, Deep Learning</span>
                            </div>
                          </div>
                        </div>

                        {/* Projects Reordered */}
                        <div className="bg-white p-3 rounded-lg border-l-4 border-indigo-500">
                          <div className="font-medium text-gray-800 mb-2">Projects - Emphasized Complexity & Scale</div>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                            <div>
                              <div className="text-xs font-medium text-red-600 mb-1">OLD (Equal Weight):</div>
                              <div className="text-xs text-gray-600 bg-red-50 p-2 rounded">
                                E-commerce Platform, Task Manager, Government Portal
                              </div>
                            </div>
                            <div>
                              <div className="text-xs font-medium text-green-600 mb-1">NEW (Google-Prioritized):</div>
                              <div className="text-xs text-gray-600 bg-green-50 p-2 rounded">
                                <span className="underline font-medium">Government Portal</span> (Complex systems), <span className="underline font-medium">Task Manager</span> (Real-time features), E-commerce Platform
                              </div>
                            </div>
                          </div>
                        </div>

                      </div>
                      
                      <div className="mt-4 p-2 bg-blue-100 rounded-lg">
                        <div className="text-xs text-blue-800 font-medium">Google Hiring Criteria Alignment:</div>
                        <div className="text-xs text-blue-700 mt-1">
                          Technical Excellence • Scale Thinking • Innovation Focus • Collaboration Skills • Learning Areas Identified
                        </div>
                      </div>
                    </div>
                  )}
                  <div className="flex gap-3">
                    <button
                      onClick={downloadResume}
                      className="flex-1 bg-purple-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-purple-700 transition-colors"
                    >
                      Download Resume
                    </button>
                    <button
                      onClick={() => setShowComparison(!showComparison)}
                      className="flex-1 bg-indigo-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-indigo-700 transition-colors"
                    >
                      {showComparison ? 'Hide' : 'Show'} Old vs New Resume
                    </button>
                    <button
                      onClick={() => setGeneratedResume(null)}
                      className="flex-1 bg-gray-200 text-gray-700 py-2 px-4 rounded-lg font-medium hover:bg-gray-300 transition-colors"
                    >
                      Regenerate
                    </button>
                  </div>
                  
                  {/* Side-by-Side Original vs Google-Optimized HTML Comparison */}
                  {showComparison && generatedResume && (
                    <div className="mt-6 p-6 bg-gray-50 border border-gray-200 rounded-lg">
                      <div className="flex items-center justify-between mb-6">
                        <h5 className="font-medium text-gray-800 flex items-center">
                          <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" />
                          </svg>
                          Resume Comparison: Original vs Google-Optimized
                        </h5>
                        
                        {/* Fit to Page Toggle */}
                        <div className="flex items-center gap-3">
                          <label className="flex items-center gap-2 text-sm text-gray-600">
                            <input
                              type="checkbox"
                              checked={fitToPage}
                              onChange={(e) => setFitToPage(e.target.checked)}
                              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
                            />
                            <span className="font-medium">📏 Fit to Page</span>
                          </label>
                        </div>
                      </div>
                      
                      <div className={`grid grid-cols-1 ${fitToPage ? 'lg:grid-cols-1' : 'xl:grid-cols-2'} gap-6`}>
                        {/* Original Resume */}
                        <div className="bg-white p-4 rounded-lg border-2 border-red-200">
                          <div className="flex items-center justify-between mb-4">
                            <h6 className="font-medium text-red-700 flex items-center">
                              <span className="w-3 h-3 bg-red-500 rounded-full mr-2"></span>
                              Original Resume
                            </h6>
                            <span className="text-xs text-red-600 bg-red-50 px-2 py-1 rounded">Before Optimization</span>
                          </div>
                          <div className={`${fitToPage ? 'h-[400px]' : 'h-[600px]'} border border-gray-300 rounded overflow-auto bg-white p-4`}>
                            <div className={`${fitToPage ? 'text-xs' : 'text-sm'}`}>
                              <div className="mb-6">
                                <h1 className={`${fitToPage ? 'text-lg' : 'text-2xl'} font-bold text-gray-900 mb-3`}>{parsedResume?.personal_info?.name}</h1>
                                <div className="text-gray-600 space-y-1">
                                  <p>{parsedResume?.personal_info?.email}</p>
                                  <p>{parsedResume?.personal_info?.phone}</p>
                                  <p>{parsedResume?.personal_info?.location}</p>
                                  <div className="mt-2">
                                    <a href={parsedResume?.personal_info?.linkedin} className="text-blue-600 mr-3">LinkedIn</a>
                                    <a href={parsedResume?.personal_info?.github} className="text-gray-700">GitHub</a>
                                  </div>
                                </div>
                              </div>
                              
                              <div className={`${fitToPage ? 'mb-3' : 'mb-6'}`}>
                                <h2 className={`${fitToPage ? 'text-sm' : 'text-lg'} font-semibold text-gray-800 mb-3 border-b border-gray-300 pb-1`}>Skills</h2>
                                <div className="flex flex-wrap gap-2">
                                  {(parsedResume?.found_skills || []).map((skill, index) => (
                                    <span key={index} className="bg-gray-200 text-gray-700 px-3 py-1 rounded text-sm">
                                      {typeof skill === 'string' ? skill : skill.skill || skill.name || 'Unknown'}
                                    </span>
                                  ))}
                                </div>
                              </div>
                              
                              <div className={`${fitToPage ? 'mb-3' : 'mb-6'}`}>
                                <h2 className={`${fitToPage ? 'text-sm' : 'text-lg'} font-semibold text-gray-800 mb-3 border-b border-gray-300 pb-1`}>Experience</h2>
                                {(parsedResume?.experience || []).map((exp, index) => (
                                  <div key={index} className={`${fitToPage ? 'mb-2 pb-2' : 'mb-4 pb-3'} border-b border-gray-100`}>
                                    <h3 className={`font-medium text-gray-900 ${fitToPage ? 'text-sm' : 'text-base'}`}>{exp.title}</h3>
                                    <p className={`text-gray-600 ${fitToPage ? 'text-xs' : 'text-sm'} font-medium`}>{exp.company} | {exp.duration}</p>
                                    <p className={`text-gray-700 ${fitToPage ? 'text-xs' : 'text-sm'} ${fitToPage ? 'mt-1' : 'mt-2'} leading-relaxed`}>{exp.description}</p>
                                  </div>
                                ))}
                              </div>
                              
                              <div className={`${fitToPage ? 'mb-3' : 'mb-6'}`}>
                                <h2 className={`${fitToPage ? 'text-sm' : 'text-lg'} font-semibold text-gray-800 mb-3 border-b border-gray-300 pb-1`}>Education</h2>
                                {(parsedResume?.education || []).map((edu, index) => (
                                  <div key={index} className={`${fitToPage ? 'mb-2' : 'mb-3'}`}>
                                    <h3 className={`font-medium text-gray-900 ${fitToPage ? 'text-sm' : ''}`}>{edu.degree}</h3>
                                    <p className={`text-gray-600 ${fitToPage ? 'text-xs' : 'text-sm'}`}>{edu.institution} | {edu.year}</p>
                                  </div>
                                ))}
                              </div>
                              
                              <div className={`${fitToPage ? 'mb-3' : 'mb-6'}`}>
                                <h2 className={`${fitToPage ? 'text-sm' : 'text-lg'} font-semibold text-gray-800 mb-3 border-b border-gray-300 pb-1`}>Projects</h2>
                                {(parsedResume?.projects || []).map((project, index) => (
                                  <div key={index} className={`${fitToPage ? 'mb-2 pb-2' : 'mb-4 pb-3'} border-b border-gray-100`}>
                                    <h3 className={`font-medium text-gray-900 ${fitToPage ? 'text-sm' : ''}`}>{project.name}</h3>
                                    <p className={`text-gray-700 ${fitToPage ? 'text-xs mt-1' : 'text-sm mt-1'} leading-relaxed`}>{project.description}</p>
                                    <p className={`text-gray-600 text-xs ${fitToPage ? 'mt-1' : 'mt-2'}`}><strong>Technologies:</strong> {project.technologies}</p>
                                  </div>
                                ))}
                              </div>
                            </div>
                          </div>
                        </div>
                        
                        {/* Google-Optimized Resume */}
                        <div className="bg-white p-4 rounded-lg border-2 border-green-200">
                          <div className="flex items-center justify-between mb-4">
                            <h6 className="font-medium text-green-700 flex items-center">
                              <span className="w-3 h-3 bg-green-500 rounded-full mr-2"></span>
                              Google-Optimized Resume
                            </h6>
                            <span className="text-xs text-green-600 bg-green-50 px-2 py-1 rounded">After AI Enhancement</span>
                          </div>
                          <div className={`${fitToPage ? 'h-[400px]' : 'h-[600px]'} border border-gray-300 rounded overflow-auto bg-white`}>
                            {generatedResume.html_content ? (
                              <div 
                                className={fitToPage ? 'text-xs' : 'text-sm'}
                                style={fitToPage ? { transform: 'scale(0.8)', transformOrigin: 'top left', width: '125%' } : {}}
                                dangerouslySetInnerHTML={{ __html: generatedResume.html_content }}
                              />
                            ) : (
                              <div className="h-full bg-gray-100 flex items-center justify-center">
                                <div className="text-center">
                                  <svg className="w-8 h-8 text-gray-400 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
                                  </svg>
                                  <p className="text-gray-500 text-sm">Generating optimized resume...</p>
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      </div>
                      
                      {/* LinkedIn & GitHub Links */}
                      <div className="mt-4 flex items-center justify-center gap-4 p-3 bg-blue-50 rounded-lg">
                        <div className="flex items-center gap-2">
                          <svg className="w-5 h-5 text-blue-600" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                          </svg>
                          <a 
                            href={parsedResume?.personal_info?.linkedin || "https://linkedin.com/in/demo-student"}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:text-blue-800 font-medium text-sm"
                          >
                            LinkedIn Profile
                          </a>
                        </div>
                        <div className="w-px h-6 bg-gray-300"></div>
                        <div className="flex items-center gap-2">
                          <svg className="w-5 h-5 text-gray-700" fill="currentColor" viewBox="0 0 24 24">
                            <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                          </svg>
                          <a 
                            href={parsedResume?.personal_info?.github || "https://github.com/demo-student"}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-gray-700 hover:text-gray-900 font-medium text-sm"
                          >
                            GitHub Profile
                          </a>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Test Options - Moved Below */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mt-4">
              <h4 className="font-medium text-blue-800 mb-3 flex items-center">
                <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                Want to test your skills?
              </h4>
              <p className="text-sm text-blue-700 mb-4">
                Take a quick assessment on <strong>Prolog Programming</strong>, <strong>OOPS</strong>, and <strong>Deep Learning</strong> to see your exact skill level.
              </p>
              <div className="flex gap-3">
                <button
                  onClick={() => onComplete(parsedResume, true)}
                  className="flex-1 bg-blue-600 text-white py-2 px-4 rounded-lg font-medium hover:bg-blue-700 transition-colors"
                >
                  Take Skill Test
                </button>
                <button
                  onClick={() => onComplete(parsedResume, false)}
                  className="flex-1 bg-gray-200 text-gray-700 py-2 px-4 rounded-lg font-medium hover:bg-gray-300 transition-colors"
                >
                  Skip Test → Roadmap
                </button>
              </div>
            </div>

            {/* Error Display */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-red-700 text-sm">{error}</p>
              </div>
            )}

            {/* Removed recommendation display - handled by Companies.jsx */}
          </div>
        )}
      </div>
    </div>
  )
}

export default ResumeParsingModal
