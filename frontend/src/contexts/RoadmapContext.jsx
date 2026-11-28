import React, { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'
import { API_BASE_URL } from '../config'

const RoadmapContext = createContext()

export const useRoadmap = () => {
  const context = useContext(RoadmapContext)
  if (!context) {
    throw new Error('useRoadmap must be used within a RoadmapProvider')
  }
  return context
}

export const RoadmapProvider = ({ children }) => {
  const [roadmapData, setRoadmapData] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [hasGeneratedRoadmap, setHasGeneratedRoadmap] = useState(false)

  // Load roadmap data from localStorage on mount
  useEffect(() => {
    const savedRoadmap = localStorage.getItem('roadmapData')
    const savedHasGenerated = localStorage.getItem('hasGeneratedRoadmap')
    
    if (savedRoadmap && savedHasGenerated === 'true') {
      try {
        const parsedRoadmap = JSON.parse(savedRoadmap)
        setRoadmapData(parsedRoadmap)
        setHasGeneratedRoadmap(true)
      } catch (error) {
        console.error('Error loading saved roadmap:', error)
        localStorage.removeItem('roadmapData')
        localStorage.removeItem('hasGeneratedRoadmap')
      }
    }
  }, [])

  // Save roadmap data to localStorage whenever it changes
  useEffect(() => {
    if (roadmapData) {
      localStorage.setItem('roadmapData', JSON.stringify(roadmapData))
      localStorage.setItem('hasGeneratedRoadmap', 'true')
    }
  }, [roadmapData])

  const startLoading = () => {
    setIsLoading(true)
  }

  const stopLoading = () => {
    setIsLoading(false)
  }

  const setRoadmap = (data) => {
    setRoadmapData(data)
    setHasGeneratedRoadmap(true)
    setIsLoading(false)
  }

  const clearRoadmap = () => {
    setRoadmapData(null)
    setHasGeneratedRoadmap(false)
    setIsLoading(false)
    localStorage.removeItem('roadmapData')
    localStorage.removeItem('hasGeneratedRoadmap')
  }

  /**
   * Generates a roadmap dynamically by calling the backend AI endpoint.
   */
  const generateRoadmap = async (missingSkills = [], companyName = 'Government Partner', userSkills = []) => {
    startLoading()
    try {
      const payload = {
        missing_skills: missingSkills.length > 0 ? missingSkills : ['Deep Learning', 'System Design', 'Cloud Computing'],
        company_name: companyName,
        user_skills: userSkills
      }
      const response = await axios.post(`${API_BASE_URL}/api/generate-roadmap`, payload)
      if (response.data) {
        setRoadmap(response.data)
        return response.data
      }
    } catch (error) {
      console.error('Error generating AI roadmap:', error)
    } finally {
      stopLoading()
    }
    return null
  }

  const generateDemoRoadmap = async () => {
    return await generateRoadmap(
      ['Deep Learning', 'System Design', 'OOPS'],
      'Target Organization',
      ['Python', 'JavaScript', 'React']
    )
  }

  const value = {
    roadmapData,
    isLoading,
    hasGeneratedRoadmap,
    startLoading,
    stopLoading,
    setRoadmap,
    clearRoadmap,
    generateRoadmap,
    generateDemoRoadmap
  }

  return (
    <RoadmapContext.Provider value={value}>
      {children}
    </RoadmapContext.Provider>
  )
}
