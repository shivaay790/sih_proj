import React, { useState, useCallback } from 'react'
import axios from 'axios'
import FileUpload from './FileUpload'

const API_BASE_URL = 'http://localhost:8000'

const ResumeParsingModal = ({ onComplete, onClose }) => {
  const [isParsing, setIsParsing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [parsedResume, setParsedResume] = useState(null)
  const [error, setError] = useState(null)
  const [showRecommendation, setShowRecommendation] = useState(false)
  const [recommendation, setRecommendation] = useState(null)
  const [isGeneratingRecommendation, setIsGeneratingRecommendation] = useState(false)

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
      const formData = new FormData()
      formData.append('file', file)
      
      const response = await axios.post(`${API_BASE_URL}/parse-resume`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      
      // Complete the progress
      clearInterval(progressInterval)
      setProgress(100)
      setParsedResume(response.data)
      
      // Wait a moment then show recommendation option
      setTimeout(() => {
        setShowRecommendation(true)
      }, 500)
    } catch (error) {
      console.error('Error parsing resume:', error)
      clearInterval(progressInterval)
      setError(error.response?.data?.detail || 'Failed to parse resume')
      setIsParsing(false)
    }
  }, [onComplete])

  const handleGenerateRecommendation = async () => {
    setIsGeneratingRecommendation(true)
    setError(null)

    try {
      // Generate recommendation for Google (ID: 1) with the parsed resume
      const response = await axios.post(`${API_BASE_URL}/recommend-internship`, {
        company_id: 1, // Google
        parsed_resume: parsedResume
      }, {
        headers: {
          'Content-Type': 'application/json'
        }
      })

      setRecommendation(response.data)
    } catch (error) {
      console.error('Error generating recommendation:', error)
      setError(error.response?.data?.detail || 'Failed to generate recommendation')
    } finally {
      setIsGeneratingRecommendation(false)
    }
  }

  const handleDownloadRecommendation = () => {
    if (recommendation?.recommendation) {
      const blob = new Blob([recommendation.recommendation], { type: 'text/plain' })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'google_internship_recommendation.txt'
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    }
  }

  const handleContinue = () => {
    onComplete(parsedResume)
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-8 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-6">
          <h3 className="text-xl font-semibold text-gray-900">
            Upload Your Resume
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
        ) : showRecommendation ? (
          <div className="space-y-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
                </svg>
              </div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                Resume Parsed Successfully!
              </h3>
              <p className="text-gray-600 mb-4">
                Found {parsedResume.skills.length} skills and {parsedResume.experience.length} work experiences
              </p>
            </div>

            {/* Recommendation Section */}
            <div className="bg-blue-50 p-4 rounded-lg">
              <h4 className="font-semibold text-blue-800 mb-2">🎯 Internship Recommendation</h4>
              <p className="text-blue-700 text-sm mb-4">
                Generate a personalized roadmap showing missing skills and government courses to help you qualify for Google's internship.
              </p>
              
              <div className="flex gap-3 justify-center">
                <button
                  onClick={handleGenerateRecommendation}
                  disabled={isGeneratingRecommendation}
                  className={`px-4 py-2 rounded-lg font-medium text-white ${
                    isGeneratingRecommendation
                      ? 'bg-gray-400 cursor-not-allowed'
                      : 'bg-blue-600 hover:bg-blue-700'
                  }`}
                >
                  {isGeneratingRecommendation ? 'Generating...' : 'Generate Recommendation'}
                </button>
                
                <button
                  onClick={handleContinue}
                  className="px-4 py-2 bg-gray-600 text-white rounded-lg font-medium hover:bg-gray-700"
                >
                  Skip & Continue
                </button>
              </div>
            </div>

            {/* Error Display */}
            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <p className="text-red-700 text-sm">{error}</p>
              </div>
            )}

            {/* Recommendation Display */}
            {recommendation && (
              <div className="space-y-4">
                <div className="flex justify-between items-center">
                  <h4 className="text-lg font-semibold text-gray-800">
                    Your Google Internship Recommendation
                  </h4>
                  <button
                    onClick={handleDownloadRecommendation}
                    className="px-3 py-1 bg-purple-600 text-white rounded text-sm hover:bg-purple-700"
                  >
                    Download
                  </button>
                </div>
                
                <div className="bg-gray-50 p-4 rounded-lg max-h-96 overflow-y-auto">
                  <pre className="whitespace-pre-wrap text-sm text-gray-700 font-mono">
                    {recommendation.recommendation}
                  </pre>
                </div>
                
                <div className="flex justify-center">
                  <button
                    onClick={handleContinue}
                    className="px-6 py-2 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors"
                  >
                    Continue to Test
                  </button>
                </div>
              </div>
            )}
          </div>
        ) : (
          <div className="text-center">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
              </svg>
            </div>
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              Resume Parsed Successfully!
            </h3>
            <p className="text-gray-600 mb-4">
              Found {parsedResume.skills.length} skills and {parsedResume.experience.length} work experiences
            </p>
            <button
              onClick={handleContinue}
              className="px-6 py-2 bg-primary-600 text-white rounded-lg font-medium hover:bg-primary-700 transition-colors"
            >
              Continue
            </button>
          </div>
        )}
      </div>
    </div>
  )
}

export default ResumeParsingModal
