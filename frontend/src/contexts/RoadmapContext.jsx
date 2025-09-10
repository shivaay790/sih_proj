import React, { createContext, useContext, useState, useEffect } from 'react'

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
    const savedRoadmapData = localStorage.getItem('roadmapData')
    const savedHasGenerated = localStorage.getItem('hasGeneratedRoadmap')
    
    if (savedRoadmapData) {
      try {
        setRoadmapData(JSON.parse(savedRoadmapData))
        setHasGeneratedRoadmap(savedHasGenerated === 'true')
      } catch (error) {
        console.error('Error loading roadmap data from localStorage:', error)
        // Clear corrupted data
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

  const value = {
    roadmapData,
    isLoading,
    hasGeneratedRoadmap,
    startLoading,
    stopLoading,
    setRoadmap,
    clearRoadmap
  }

  return (
    <RoadmapContext.Provider value={value}>
      {children}
    </RoadmapContext.Provider>
  )
}
