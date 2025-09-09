import React, { useState, useCallback } from 'react'
import axios from 'axios'
import FileUpload from './FileUpload'

const API_BASE_URL = 'http://localhost:8000'

const ResumeParsingModal = ({ onComplete, onClose }) => {
  const [isParsing, setIsParsing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [parsedResume, setParsedResume] = useState(null)
  const [error, setError] = useState(null)
  // Removed recommendation-related state since this modal only handles resume parsing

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
      
      // Wait a moment then return parsed data to parent
      setTimeout(() => {
        onComplete(response.data)
      }, 500)
    } catch (error) {
      console.error('Error parsing resume:', error)
      clearInterval(progressInterval)
      setError(error.response?.data?.detail || 'Failed to parse resume')
      setIsParsing(false)
    }
  }, [onComplete])

  // Removed handleGenerateRecommendation function - this is now handled by Companies.jsx

  // Removed recommendation-related functions - this modal only handles resume parsing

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
        ) : (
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

            <p className="text-sm text-gray-500">
              Proceeding to generate your personalized roadmap...
            </p>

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
