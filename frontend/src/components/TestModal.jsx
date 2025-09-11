import React, { useState, useEffect, useCallback } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const TestModal = ({ onSubmit, onSkip, onClose, parsedResume, companyId, companyName }) => {
  const [questions, setQuestions] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [answers, setAnswers] = useState([])
  const [loading, setLoading] = useState(true)
  const [questionsFetched, setQuestionsFetched] = useState(false)

  const fetchQuestions = useCallback(async () => {
    console.log("🚨 FETCH QUESTIONS CALLED - Checking if already fetched...")
    if (questionsFetched) {
      console.log("🚨 QUESTIONS ALREADY FETCHED - Skipping duplicate call")
      return
    }
    
    console.log("🚨 STARTING QUESTION FETCH - Will set questionsFetched to true AFTER successful generation")
    
    try {
      console.log("📋 PARSED RESUME ANALYSIS:")
      console.log("   - Resume ID:", parsedResume.id || "N/A")
      console.log("   - User Name:", parsedResume.name || "N/A")
      console.log("   - Total Skills Found:", parsedResume.skills?.length || 0)
      console.log("   - Skills List:", parsedResume.skills?.map(s => s.skill) || [])
      
      // Extract missing skills from parsed resume
      const userSkills = parsedResume.skills.map(skill => skill.skill)
      
      // Get company requirements to find missing skills
      const companyResponse = await axios.get(`${API_BASE_URL}/database/companies`)
      const company = companyResponse.data.companies.find(c => c.id === companyId)
      
      if (!company) {
        throw new Error('Company not found')
      }
      
      const requiredSkills = company.internship_requirements || []
      const missingSkills = requiredSkills.filter(skill => 
        !userSkills.some(userSkill => 
          userSkill.toLowerCase().includes(skill.toLowerCase()) || 
          skill.toLowerCase().includes(userSkill.toLowerCase())
        )
      )
      
      console.log("🔍 SKILL ANALYSIS:")
      console.log("   - Company:", company.name)
      console.log("   - User Skills:", userSkills)
      console.log("   - Required Skills:", requiredSkills)
      console.log("   - Missing Skills:", missingSkills)
      console.log("   - Skills to Test:", missingSkills.length > 0 ? missingSkills : requiredSkills)
      
      let response;
      if (missingSkills.length === 0) {
        console.log('No missing skills found, using all required skills for questions')
        // If no missing skills, use all required skills for questions
        response = await axios.post(`${API_BASE_URL}/test-questions`, {
          missing_skills: requiredSkills,
          company_name: companyName || company.company_name
        })
      } else {
        response = await axios.post(`${API_BASE_URL}/test-questions`, {
          missing_skills: missingSkills,
          company_name: companyName || company.company_name
        })
      }
      
      setQuestions(response.data)
      setAnswers(new Array(response.data.length).fill(-1))
      console.log("✅ QUESTIONS FETCHED SUCCESSFULLY - Count:", response.data.length)
      console.log("🚨 SETTING questionsFetched to TRUE - No more generation will happen")
      setQuestionsFetched(true)
    } catch (error) {
      console.error('Error fetching questions:', error)
    } finally {
      setLoading(false)
    }
  }, [parsedResume, companyId, questionsFetched])

  useEffect(() => {
    console.log("🚨 USEEFFECT TRIGGERED - parsedResume:", !!parsedResume, "companyId:", companyId, "questionsFetched:", questionsFetched)
    if (parsedResume && companyId && !questionsFetched) {
      console.log("🚨 CALLING FETCH QUESTIONS FROM USEEFFECT")
      fetchQuestions()
    } else if (!parsedResume || !companyId) {
      console.error('Missing required data: parsedResume or companyId')
      setLoading(false)
    } else if (questionsFetched) {
      console.log("🚨 QUESTIONS ALREADY FETCHED - Skipping useEffect call")
    }
  }, [parsedResume, companyId, questionsFetched]) // Removed fetchQuestions from dependencies

  const handleAnswerSelect = (answerIndex) => {
    const newAnswers = [...answers]
    newAnswers[currentQuestion] = answerIndex
    setAnswers(newAnswers)
  }

  const handleNext = () => {
    if (currentQuestion < questions.length - 1) {
      setCurrentQuestion(currentQuestion + 1)
    }
  }

  const handlePrevious = () => {
    if (currentQuestion > 0) {
      setCurrentQuestion(currentQuestion - 1)
    }
  }

  const handleSubmit = () => {
    // Fill any unanswered questions with -1 (no answer)
    const finalAnswers = answers.map(answer => answer === -1 ? 0 : answer)
    onSubmit(finalAnswers)
  }

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        </div>
      </div>
    )
  }

  if (questions.length === 0) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8 max-w-md w-full mx-4">
          <p className="text-center text-gray-600">No questions available</p>
          <button
            onClick={onClose}
            className="mt-4 w-full py-2 px-4 bg-gray-200 text-gray-700 rounded-md hover:bg-gray-300"
          >
            Close
          </button>
        </div>
      </div>
    )
  }

  const question = questions[currentQuestion]

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-hidden">
        {/* Government Header */}
        <div 
          className="text-white p-6 relative"
          style={{
            backgroundImage: 'url(/assets/image_copy_3.png)',
            backgroundSize: 'cover',
            backgroundPosition: 'center',
            backgroundRepeat: 'no-repeat'
          }}
        >
          {/* Light overlay for better text readability */}
          <div className="absolute inset-0 bg-black/20"></div>
          <div className="relative z-10">
            <div className="flex justify-between items-center">
              <div>
                <h3 className="text-2xl font-bold">
                  Skill Assessment Test
                </h3>
                <p className="text-blue-100 mt-1">
                  Government of India - Ministry of Education
                </p>
              </div>
              <button
                onClick={onClose}
                className="text-white hover:text-blue-200 transition-colors"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        {/* Test Content */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-120px)]">

          {/* Progress */}
          <div className="mb-6">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span className="font-medium">Question {currentQuestion + 1} of {questions.length}</span>
              <span className="font-medium">{Math.round(((currentQuestion + 1) / questions.length) * 100)}% Complete</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-3">
              <div 
                className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                style={{ width: `${((currentQuestion + 1) / questions.length) * 100}%` }}
              ></div>
            </div>
          </div>

          {/* Question */}
          <div className="mb-8">
            <div className="bg-gray-50 rounded-lg p-6 mb-6">
              <h4 className="text-xl font-semibold text-gray-900 mb-2">
                {question.question}
              </h4>
              {question.skill && (
                <div className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
                  {question.skill}
                </div>
              )}
            </div>
            
            <div className="space-y-3">
              {question.options.map((option, index) => (
                <label
                  key={index}
                  className={`flex items-center p-4 rounded-lg border cursor-pointer transition-all duration-200 ${
                    answers[currentQuestion] === index
                      ? 'border-blue-500 bg-blue-50 shadow-md'
                      : 'border-gray-200 hover:border-blue-300 hover:bg-gray-50'
                  }`}
                >
                  <input
                    type="radio"
                    name={`question-${currentQuestion}`}
                    value={index}
                    checked={answers[currentQuestion] === index}
                    onChange={() => handleAnswerSelect(index)}
                    className="sr-only"
                  />
                  <div className={`w-5 h-5 rounded-full border-2 mr-4 flex items-center justify-center ${
                    answers[currentQuestion] === index
                      ? 'border-blue-500 bg-blue-500'
                      : 'border-gray-300'
                  }`}>
                    {answers[currentQuestion] === index && (
                      <div className="w-2 h-2 bg-white rounded-full"></div>
                    )}
                  </div>
                  <span className="text-gray-700 font-medium">{option}</span>
                </label>
              ))}
            </div>
          </div>

          {/* Navigation */}
          <div className="flex justify-between items-center pt-6 border-t border-gray-200">
            <div className="flex space-x-3">
              <button
                onClick={handlePrevious}
                disabled={currentQuestion === 0}
                className={`px-6 py-2 rounded-lg font-medium transition-colors ${
                  currentQuestion === 0
                    ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                Previous
              </button>
              
              {currentQuestion < questions.length - 1 ? (
                <button
                  onClick={handleNext}
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg font-medium hover:bg-blue-700 transition-colors"
                >
                  Next
                </button>
              ) : (
                <button
                  onClick={handleSubmit}
                  className="px-6 py-2 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700 transition-colors"
                >
                  Submit Test
                </button>
              )}
            </div>

            <button
              onClick={onSkip}
              className="px-6 py-2 text-gray-600 hover:text-gray-800 font-medium border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
            >
              Skip Test
            </button>
          </div>

          {/* Question Navigation Dots */}
          <div className="flex justify-center mt-6 space-x-2">
            {questions.map((_, index) => (
              <button
                key={index}
                onClick={() => setCurrentQuestion(index)}
                className={`w-3 h-3 rounded-full transition-colors ${
                  index === currentQuestion
                    ? 'bg-blue-600'
                    : answers[index] !== -1
                    ? 'bg-green-500'
                    : 'bg-gray-300'
                }`}
                title={`Question ${index + 1}${answers[index] !== -1 ? ' (Answered)' : ''}`}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default TestModal
