import React, { createContext, useContext, useState, useEffect } from 'react'

const AuthContext = createContext()

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null)
  const [isAuthenticated, setIsAuthenticated] = useState(false)
  const [isLoading, setIsLoading] = useState(true)

  // Load user data from localStorage on mount
  useEffect(() => {
    const savedUser = localStorage.getItem('currentUser')
    const savedAuth = localStorage.getItem('isAuthenticated')
    
    if (savedUser && savedAuth === 'true') {
      try {
        setUser(JSON.parse(savedUser))
        setIsAuthenticated(true)
      } catch (error) {
        console.error('Error loading user data:', error)
        localStorage.removeItem('currentUser')
        localStorage.removeItem('isAuthenticated')
      }
    }
    setIsLoading(false)
  }, [])

  // Hardcoded users database (for demo purposes)
  const usersDatabase = [
    {
      id: '1',
      email: 'demo.student@example.com',
      password: 'password123',
      profile: {
        firstName: 'Demo',
        lastName: 'Student',
        email: 'demo.student@example.com',
        phone: '+91 9876543210',
        dateOfBirth: '1999-05-15',
        gender: 'Male',
        address: {
          street: '123 MG Road',
          city: 'Mumbai',
          state: 'Maharashtra',
          pincode: '400001',
          country: 'India'
        },
        education: {
          degree: 'Bachelor of Computer Science',
          institution: 'IIT Mumbai',
          year: '2021',
          cgpa: '8.5'
        },
        skills: ['Python', 'React', 'Node.js', 'Machine Learning', 'Data Science'],
        experience: [
          {
            company: 'Tech Innovations Ltd',
            role: 'Software Intern',
            duration: '6 months',
            description: 'Worked on web development projects using React and Node.js'
          }
        ],
        projects: [
          {
            name: 'E-commerce Platform',
            tech: 'React, Node.js, MongoDB',
            description: 'Built a full-stack e-commerce platform with payment integration'
          },
          {
            name: 'ML Stock Predictor',
            tech: 'Python, TensorFlow, Flask',
            description: 'Developed a machine learning model to predict stock prices'
          }
        ],
        socialLinks: {
          linkedin: 'https://linkedin.com/in/demo-student',
          github: 'https://github.com/demo-student',
          portfolio: 'https://demo-student.dev'
        },
        documents: {
          resume: '/documents/demo-student-resume.pdf',
          certificates: [
            '/documents/python-certification.pdf',
            '/documents/react-certification.pdf'
          ]
        },
        achievements: [
          'Winner - National Coding Competition 2022',
          'Best Project Award - College Tech Fest',
          'Google Code-in Finalist'
        ],
        interests: ['AI/ML', 'Web Development', 'Open Source', 'Competitive Programming'],
        languages: ['English', 'Hindi', 'Gujarati'],
        joinDate: '2024-01-15',
        profileCompletion: 95
      }
    }
  ]

  const login = (email, password) => {
    const user = usersDatabase.find(u => u.email === email && u.password === password)
    
    if (user) {
      setUser(user)
      setIsAuthenticated(true)
      localStorage.setItem('currentUser', JSON.stringify(user))
      localStorage.setItem('isAuthenticated', 'true')
      return { success: true, user }
    } else {
      return { success: false, error: 'Invalid email or password' }
    }
  }

  const register = (userData) => {
    // Check if user already exists
    const existingUser = usersDatabase.find(u => u.email === userData.email)
    
    if (existingUser) {
      return { success: false, error: 'User with this email already exists' }
    }

    // Create new user
    const newUser = {
      id: Date.now().toString(),
      email: userData.email,
      password: userData.password,
      profile: {
        ...userData,
        joinDate: new Date().toISOString().split('T')[0],
        profileCompletion: calculateProfileCompletion(userData)
      }
    }

    // Add to database (in real app, this would be an API call)
    usersDatabase.push(newUser)
    
    // Auto-login after registration
    setUser(newUser)
    setIsAuthenticated(true)
    localStorage.setItem('currentUser', JSON.stringify(newUser))
    localStorage.setItem('isAuthenticated', 'true')
    
    return { success: true, user: newUser }
  }

  const logout = () => {
    setUser(null)
    setIsAuthenticated(false)
    localStorage.removeItem('currentUser')
    localStorage.removeItem('isAuthenticated')
  }

  const updateProfile = (updatedData) => {
    if (user) {
      const updatedUser = {
        ...user,
        profile: {
          ...user.profile,
          ...updatedData,
          profileCompletion: calculateProfileCompletion({ ...user.profile, ...updatedData })
        }
      }
      setUser(updatedUser)
      localStorage.setItem('currentUser', JSON.stringify(updatedUser))
      
      // Update in database
      const userIndex = usersDatabase.findIndex(u => u.id === user.id)
      if (userIndex !== -1) {
        usersDatabase[userIndex] = updatedUser
      }
      
      return { success: true, user: updatedUser }
    }
    return { success: false, error: 'No user logged in' }
  }

  const calculateProfileCompletion = (profile) => {
    const fields = [
      profile.firstName, profile.lastName, profile.email, profile.phone,
      profile.dateOfBirth, profile.gender, profile.address?.city, profile.education?.degree,
      profile.skills?.length > 0, profile.socialLinks?.linkedin
    ]
    const completedFields = fields.filter(field => field && field !== '').length
    return Math.round((completedFields / fields.length) * 100)
  }

  const value = {
    user,
    isAuthenticated,
    isLoading,
    login,
    register,
    logout,
    updateProfile,
    usersDatabase // For demo purposes
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
