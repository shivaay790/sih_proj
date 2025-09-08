import React, { useState } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const ScraperModal = ({ onClose }) => {
  const [isGenerating, setIsGenerating] = useState(false)
  const [roadmapContent, setRoadmapContent] = useState(null)
  const [error, setError] = useState(null)

  const handleGenerateRoadmap = async () => {
    setIsGenerating(true)
    setError(null)
    setRoadmapContent(null)

    try {
      const response = await axios.post(`${API_BASE_URL}/generate-roadmap`)
      
      if (response.data.status === 'success') {
        setRoadmapContent(response.data.roadmap_content)
      } else {
        setError('Failed to generate roadmap')
      }
    } catch (error) {
      console.error('Error generating roadmap:', error)
      setError(error.response?.data?.detail || 'Failed to generate roadmap')
    } finally {
      setIsGenerating(false)
    }
  }

  const handleDownloadRoadmap = () => {
    if (roadmapContent) {
      const blob = new Blob([roadmapContent], { type: 'text/plain' })
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'google_roadmap.txt'
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-8 max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-gray-800">
            Government Course Scraper
          </h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ×
          </button>
        </div>

        <div className="space-y-6">
          {/* Description */}
          <div className="bg-blue-50 p-4 rounded-lg">
            <h3 className="font-semibold text-blue-800 mb-2">What this does:</h3>
            <ul className="text-blue-700 text-sm space-y-1">
              <li>• Finds missing skills between Google requirements and resume</li>
              <li>• Searches government sites: bharatskills.gov.in, skillindiadigital.gov.in, swayam.gov.in, ndl.gov.in</li>
              <li>• Generates a roadmap with course links and durations</li>
              <li>• Creates google_roadmap.txt file</li>
            </ul>
          </div>

          {/* Generate Button */}
          <div className="text-center">
            <button
              onClick={handleGenerateRoadmap}
              disabled={isGenerating}
              className={`px-6 py-3 rounded-lg font-semibold text-white ${
                isGenerating
                  ? 'bg-gray-400 cursor-not-allowed'
                  : 'bg-green-600 hover:bg-green-700'
              }`}
            >
              {isGenerating ? 'Generating Roadmap...' : 'Generate Government Roadmap'}
            </button>
          </div>

          {/* Error Display */}
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <p className="text-red-700">{error}</p>
            </div>
          )}

          {/* Roadmap Content */}
          {roadmapContent && (
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="text-lg font-semibold text-gray-800">
                  Generated Roadmap
                </h3>
                <button
                  onClick={handleDownloadRoadmap}
                  className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
                >
                  Download TXT
                </button>
              </div>
              
              <div className="bg-gray-50 p-4 rounded-lg">
                <pre className="whitespace-pre-wrap text-sm text-gray-700 font-mono">
                  {roadmapContent}
                </pre>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default ScraperModal
