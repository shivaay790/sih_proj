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

  const generateDemoRoadmap = () => {
    const demoRoadmap = {
      "roadmapTitle": "Google Internship Skill Development Roadmap",
      "generatedAt": new Date().toISOString(),
      "company": {
        "name": "Google",
        "requirements": ["Deep Learning", "Prolog Programming", "OOPS"]
      },
      "candidate": {
        "name": "Demo User",
        "skills": ["Python", "JavaScript", "React"]
      },
      "recommendations": [
        {
          "id": 1,
          "rank": 1,
          "title": "Deep Learning",
          "description": "Learn Deep Learning fundamentals including neural networks, CNN, RNN, and modern architectures",
          "duration": "12 weeks",
          "category": "Machine Learning",
          "relevance": 0.9,
          "resources": [
            {
              "title": "Deep Learning",
              "provider": "NPTEL",
              "url": "https://nptel.ac.in/courses/106105215",
              "type": "course"
            },
            {
              "title": "Deep Learning Specialization",
              "provider": "NPTEL",
              "url": "https://nptel.ac.in/courses/106106201",
              "type": "course"
            }
          ],
          "tags": ["AI", "Neural Networks", "Deep Learning"],
          "prerequisites": ["Python", "Mathematics"]
        },
        {
          "id": 2,
          "rank": 2,
          "title": "Prolog Programming",
          "description": "Master logic programming with Prolog for AI and expert systems development",
          "duration": "8 weeks",
          "category": "Programming Languages",
          "relevance": 0.8,
          "resources": [
            {
              "title": "Prolog Programming",
              "provider": "SWAYAM",
              "url": "https://onlinecourses.swayam2.ac.in/nou23_cs14/preview",
              "type": "course"
            }
          ],
          "tags": ["Logic Programming", "AI", "Prolog"],
          "prerequisites": ["Basic Programming"]
        },
        {
          "id": 3,
          "rank": 3,
          "title": "Object Oriented Programming (OOPS)",
          "description": "Learn object-oriented programming concepts, design patterns, and best practices",
          "duration": "8 weeks",
          "category": "Programming Fundamentals",
          "relevance": 0.85,
          "resources": [
            {
              "title": "Object Oriented Programming",
              "provider": "NPTEL",
              "url": "https://nptel.ac.in/courses/106107574",
              "type": "course"
            },
            {
              "title": "Object Oriented Programming in Java",
              "provider": "NPTEL",
              "url": "https://nptel.ac.in/courses/106105224",
              "type": "course"
            }
          ],
          "tags": ["OOP", "Design Patterns", "Software Engineering"],
          "prerequisites": ["Basic Programming"]
        }
      ],
      "summary": "Complete 3 essential skills to meet Google internship requirements. Focus on Deep Learning for AI roles, Prolog for logic programming, and OOPS for software engineering fundamentals.",
      "totalSteps": 3
    }
    
    setRoadmap(demoRoadmap)
    return demoRoadmap
  }

  const value = {
    roadmapData,
    isLoading,
    hasGeneratedRoadmap,
    startLoading,
    stopLoading,
    setRoadmap,
    clearRoadmap,
    generateDemoRoadmap
  }

  return (
    <RoadmapContext.Provider value={value}>
      {children}
    </RoadmapContext.Provider>
  )
}
