import React, { useState, useEffect, useCallback } from 'react'
import axios from 'axios'

const API_BASE_URL = 'http://localhost:8000'

const TestModal = ({ onSubmit, onSkip, onClose, parsedResume, companyId, companyName }) => {
  const [questions, setQuestions] = useState([])
  const [currentQuestion, setCurrentQuestion] = useState(0)
  const [answers, setAnswers] = useState([])
  const [loading, setLoading] = useState(true)
  const [questionsFetched, setQuestionsFetched] = useState(false)
  const [testCompleted, setTestCompleted] = useState(false)
  const [countdown, setCountdown] = useState(3)

  const fetchQuestions = useCallback(async () => {
    console.log("🚨 Generating hardcoded questions based on missing skills...")
    if (questionsFetched) {
      console.log("🚨 QUESTIONS ALREADY FETCHED - Skipping duplicate call")
      return
    }
    
    try {
      // Hardcoded questions specifically focused on OOPS, Prolog Programming, and Deep Learning
      const hardcodedQuestions = [
        // Prolog Programming Questions (3 questions)
        {
          id: 1,
          text: "In Prolog, what is the correct syntax to define a fact that 'John is the father of Mary'?",
          options: [
            "father(john, mary).",
            "John father Mary.",
            "father(Mary, John).",
            "john.father(mary)"
          ],
          correct_answer: 0,
          skill: "Prolog Programming"
        },
        {
          id: 2,
          text: "What does the cut operator (!) do in Prolog?",
          options: [
            "It terminates the program",
            "It prevents backtracking beyond that point",
            "It cuts strings into pieces",
            "It removes duplicate solutions"
          ],
          correct_answer: 1,
          skill: "Prolog Programming"
        },
        {
          id: 3,
          text: "How do you define a recursive rule in Prolog to find ancestors?",
          options: [
            "ancestor(X,Y) :- parent(X,Y); parent(X,Z), ancestor(Z,Y).",
            "ancestor(X,Y) = parent(X,Y) + ancestor(parent(X,Z), Y).",
            "ancestor(X,Y) { return parent(X,Y) || ancestor(Z,Y); }",
            "def ancestor(X,Y): return parent(X,Y) or ancestor(Z,Y)"
          ],
          correct_answer: 0,
          skill: "Prolog Programming"
        },
        
        // OOPS Questions (4 questions)
        {
          id: 4,
          text: "Which OOP principle allows a child class to provide a specific implementation of a method that is already defined in its parent class?",
          options: [
            "Encapsulation",
            "Abstraction",
            "Polymorphism",
            "Inheritance"
          ],
          correct_answer: 2,
          skill: "OOPS"
        },
        {
          id: 5,
          text: "What is the difference between method overloading and method overriding?",
          options: [
            "Overloading changes method name, overriding changes parameters",
            "Overloading has same name different parameters, overriding redefines parent method",
            "Overloading is for static methods, overriding is for instance methods",
            "There is no difference between them"
          ],
          correct_answer: 1,
          skill: "OOPS"
        },
        {
          id: 6,
          text: "What is an abstract class in OOP?",
          options: [
            "A class that cannot be instantiated and may contain abstract methods",
            "A class with all private methods",
            "A class that only contains static methods",
            "A class that can only be inherited once"
          ],
          correct_answer: 0,
          skill: "OOPS"
        },
        {
          id: 7,
          text: "What is the purpose of access modifiers (private, protected, public) in OOP?",
          options: [
            "To improve code performance",
            "To control visibility and access to class members",
            "To define the order of method execution",
            "To specify data types of variables"
          ],
          correct_answer: 1,
          skill: "OOPS"
        },
        
        // Deep Learning Questions (3 questions)
        {
          id: 8,
          text: "What is the main difference between supervised and unsupervised learning in deep learning?",
          options: [
            "Supervised uses labeled data, unsupervised uses unlabeled data",
            "Supervised is faster, unsupervised is more accurate",
            "Supervised uses neural networks, unsupervised uses decision trees",
            "Supervised is for classification, unsupervised is for regression"
          ],
          correct_answer: 0,
          skill: "Deep Learning"
        },
        {
          id: 9,
          text: "What is a Convolutional Neural Network (CNN) primarily used for?",
          options: [
            "Natural language processing",
            "Time series forecasting",
            "Image recognition and computer vision",
            "Database optimization"
          ],
          correct_answer: 2,
          skill: "Deep Learning"
        },
        {
          id: 10,
          text: "What is the purpose of the loss function in deep learning?",
          options: [
            "To add more layers to the network",
            "To measure how well the model's predictions match the actual targets",
            "To prevent the model from overfitting",
            "To initialize the weights of the network"
          ],
          correct_answer: 1,
          skill: "Deep Learning"
        }
      ]
      
      console.log("✅ Generated 10 hardcoded questions based on missing skills:")
      console.log("   - Prolog Programming: 3 questions")
      console.log("   - OOPS: 4 questions") 
      console.log("   - Deep Learning: 3 questions")
      
      // Simulate a brief loading delay
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      setQuestions(hardcodedQuestions)
      setAnswers(new Array(hardcodedQuestions.length).fill(null))
      setQuestionsFetched(true)
      setLoading(false)
      
      console.log("✅ HARDCODED QUESTIONS READY - Total:", hardcodedQuestions.length)
    } catch (error) {
      console.error('Error generating questions:', error)
    } finally {
      setLoading(false)
    }
  }, [questionsFetched])

  useEffect(() => {
    console.log("🚨 USEEFFECT TRIGGERED - questionsFetched:", questionsFetched)
    if (!questionsFetched) {
      console.log("🚨 CALLING FETCH QUESTIONS FROM USEEFFECT")
      fetchQuestions()
    } else {
      console.log("🚨 QUESTIONS ALREADY FETCHED - Skipping useEffect call")
    }
  }, [fetchQuestions, questionsFetched])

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
    // Mark test as completed and start countdown
    setTestCompleted(true)
    
    // Start countdown from 3 seconds
    let timeLeft = 3
    setCountdown(timeLeft)
    
    const countdownInterval = setInterval(() => {
      timeLeft -= 1
      setCountdown(timeLeft)
      
      if (timeLeft <= 0) {
        clearInterval(countdownInterval)
        // Fill any unanswered questions with default answer
        const finalAnswers = answers.map(answer => answer === null ? 0 : answer)
        onSubmit(finalAnswers)
      }
    }, 1000)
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

  if (testCompleted) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8 max-w-md w-full mx-4 text-center">
          <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
            <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Test Completed Successfully!
          </h3>
          <p className="text-gray-600 mb-4">
            Thank you for completing the assessment on <strong>Prolog Programming</strong>, <strong>OOPS</strong>, and <strong>Deep Learning</strong>.
          </p>
          <div className="text-center">
            <div className="text-3xl font-bold text-blue-600 mb-2">{countdown}</div>
            <p className="text-sm text-gray-500">
              Redirecting to your personalized roadmap...
            </p>
          </div>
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

  // Add debugging
  console.log("🔍 TestModal Debug Info:")
  console.log("   - Total questions:", questions.length)
  console.log("   - Current question index:", currentQuestion)
  console.log("   - Current question:", question)
  console.log("   - Loading state:", loading)
  console.log("   - Questions fetched:", questionsFetched)

  // Safety check - if no current question, show loading
  if (!question) {
    return (
      <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
        <div className="bg-white rounded-lg p-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
          <p className="text-center mt-4 text-gray-600">Loading questions...</p>
        </div>
      </div>
    )
  }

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
                {question.text}
              </h4>
              {question.skill && (
                <div className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded-full">
                  {question.skill}
                </div>
              )}
            </div>
            
            <div className="space-y-3">
              {question.options && question.options.length > 0 ? question.options.map((option, index) => (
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
              )) : (
                <div className="text-center p-4 text-gray-600">
                  <p>No options available for this question.</p>
                </div>
              )}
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
