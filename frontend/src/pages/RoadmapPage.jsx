import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useRoadmap } from '../contexts/RoadmapContext';

const RoadmapPage = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const { roadmapData, isLoading, hasGeneratedRoadmap, setRoadmap, generateDemoRoadmap } = useRoadmap();
  const [currentStep, setCurrentStep] = useState(0);
  const [completedSteps, setCompletedSteps] = useState(new Set());
  const [showModal, setShowModal] = useState(false);
  const [selectedStep, setSelectedStep] = useState(null);

  useEffect(() => {
    console.log("=" * 80)
    console.log("🎨 STARTING ROADMAP PAGE: useEffect")
    console.log("=" * 80)
    console.log("📍 Location state:", location.state)
    console.log("📊 Context roadmap data:", roadmapData)
    console.log("⏳ Is loading:", isLoading)
    console.log("✅ Has generated roadmap:", hasGeneratedRoadmap)
    
    // Get data from navigation state (new data from recommendation generation)
    if (location.state && location.state.recommendationData) {
      console.log("✅ Found new recommendation data in location state")
      console.log("📊 Recommendation data:", location.state.recommendationData)
      console.log("📋 Roadmap title:", location.state.recommendationData.roadmapTitle)
      console.log("🏢 Company:", location.state.recommendationData.company?.name)
      console.log("📚 Recommendations count:", location.state.recommendationData.recommendations?.length || 0)
      console.log("📝 Recommendations:", location.state.recommendationData.recommendations?.map(r => r.title))
      
      // Store the new data in context
      setRoadmap(location.state.recommendationData);
      console.log("✅ Recommendation data stored in context")
    } else if (!hasGeneratedRoadmap && !isLoading) {
      console.log("❌ No roadmap data available and not loading")
      console.log("📝 User needs to generate a roadmap first")
    } else if (hasGeneratedRoadmap && roadmapData) {
      console.log("✅ Using existing roadmap data from context")
    }
    console.log("=" * 80)
    console.log("✅ COMPLETED ROADMAP PAGE: useEffect")
    console.log("=" * 80)
  }, [location.state, roadmapData, isLoading, hasGeneratedRoadmap, setRoadmap]);

  // Consume the structured schema data directly
  const steps = roadmapData?.recommendations || [];
  const totalSteps = steps.length;
  const completedCount = completedSteps.size;
  const progressPercentage = totalSteps > 0 ? Math.round((completedCount / totalSteps) * 100) : 0;

  // Log component rendering data
  console.log("🎨 ROADMAP PAGE RENDERING:")
  console.log("   📊 Roadmap data available:", !!roadmapData)
  console.log("   ⏳ Is loading:", isLoading)
  console.log("   ✅ Has generated roadmap:", hasGeneratedRoadmap)
  console.log("   📚 Steps count:", totalSteps)
  console.log("   ✅ Completed steps:", completedCount)
  console.log("   📈 Progress percentage:", progressPercentage)
  console.log("   📝 Step titles:", steps.map(s => s.title))

  const showStepDetails = (step) => {
    console.log("🔍 Showing step details for:", step.title)
    console.log("   📝 Step description:", step.description)
    console.log("   📚 Resources count:", step.resources?.length || 0)
    console.log("   ⏱️ Duration:", step.duration)
    console.log("   🏷️ Category:", step.category)
    console.log("   ⭐ Relevance:", step.relevance)
    setSelectedStep(step);
    setShowModal(true);
  };

  const markStepComplete = (stepId) => {
    console.log("✅ Marking step as complete:", stepId)
    console.log("   📊 Previous completed steps:", Array.from(completedSteps))
    setCompletedSteps(prev => {
      const newSet = new Set([...prev, stepId]);
      console.log("   📊 New completed steps:", Array.from(newSet))
      return newSet;
    });
    setShowModal(false);
    console.log("✅ Step marked complete and modal closed")
  };

  const resetProgress = () => {
    console.log("🔄 Resetting progress...")
    if (window.confirm('Are you sure you want to reset all progress?')) {
      console.log("✅ User confirmed reset")
      setCompletedSteps(new Set());
      setCurrentStep(0);
      console.log("🔄 Progress reset completed")
    } else {
      console.log("❌ User cancelled reset")
    }
  };

  const exportProgress = () => {
    // Create CSV data with the requested columns
    const csvHeaders = ['Topics', 'Description', 'Link1', 'Link2', 'Estimated Time'];
    
    // Convert roadmap steps to CSV rows
    const csvRows = steps.map(step => {
      const link1 = step.resources && step.resources[0] ? step.resources[0].url : '';
      const link2 = step.resources && step.resources[1] ? step.resources[1].url : '';
      
      return [
        step.title || '',
        step.description || '',
        link1,
        link2,
        step.duration || ''
      ];
    });
    
    // Combine headers and rows
    const csvContent = [csvHeaders, ...csvRows]
      .map(row => row.map(field => `"${field.replace(/"/g, '""')}"`).join(','))
      .join('\n');
    
    // Create and download CSV file
    const dataBlob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(dataBlob);
    link.download = `roadmap-export-${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
  };

  const getStepStatus = (step, index) => {
    if (completedSteps.has(step.id)) return 'completed';
    if (index === currentStep) return 'current';
    return 'pending';
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed': return 'fas fa-check-circle';
      case 'current': return 'fas fa-play-circle';
      default: return 'fas fa-clock';
    }
  };

  const getStatusText = (status) => {
    switch (status) {
      case 'completed': return 'Completed';
      case 'current': return 'Current';
      default: return 'Pending';
    }
  };

  // Show loading state when scraper is running
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center">
        <div className="bg-white rounded-lg p-8 max-w-md mx-4 text-center shadow-lg">
          <div className="mx-auto w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mb-6">
            <svg className="w-12 h-12 text-blue-600 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold mb-4 text-gray-800">Generating Your Roadmap</h3>
          <p className="text-gray-600 mb-6">
            Our AI is analyzing your skills and finding the best courses for you. This may take a few moments...
          </p>
          <div className="flex items-center justify-center space-x-2">
            <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce"></div>
            <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce" style={{animationDelay: '0.1s'}}></div>
            <div className="w-2 h-2 bg-blue-600 rounded-full animate-bounce" style={{animationDelay: '0.2s'}}></div>
          </div>
        </div>
      </div>
    );
  }

  // Show blank state when no roadmap has been generated
  if (!hasGeneratedRoadmap || !roadmapData || steps.length === 0) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center">
        <div className="bg-white rounded-lg p-8 max-w-md mx-4 text-center shadow-lg">
          <div className="mx-auto w-24 h-24 bg-gray-100 rounded-full flex items-center justify-center mb-6">
            <svg className="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
          <h3 className="text-xl font-semibold mb-4 text-gray-800">No Roadmap Generated Yet</h3>
          <p className="text-gray-600 mb-6">
            Upload your resume and generate a recommendation to see your personalized learning roadmap, or try our demo roadmap.
          </p>
          <div className="space-y-3">
            <button
              onClick={() => navigate('/companies')}
              className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg hover:bg-blue-700 transition-colors"
            >
              Generate Real Roadmap
            </button>
            <button
              onClick={generateDemoRoadmap}
              className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-colors"
            >
              Try Demo Roadmap (Google Internship)
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <>
      {/* Add the component design styles */}
      <style jsx>{`
        body {
          font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
          background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
          min-height: 100vh;
          color: #333;
          line-height: 1.6;
        }

        .container {
          max-width: 1200px;
          margin: 0 auto;
          padding: 20px;
        }

        .header {
          text-align: center;
          margin-bottom: 40px;
          background: rgba(255, 255, 255, 0.95);
          backdrop-filter: blur(10px);
          border-radius: 20px;
          padding: 40px 20px;
          box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
          border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .title {
          font-size: 3rem;
          font-weight: 700;
          color: #2d3748;
          margin-bottom: 10px;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 15px;
        }

        .title i {
          color: #667eea;
          font-size: 2.5rem;
        }

        .subtitle {
          font-size: 1.2rem;
          color: #718096;
          margin-bottom: 30px;
          font-weight: 400;
        }

        .progress-overview {
          max-width: 600px;
          margin: 0 auto;
        }

        .progress-stats {
          display: flex;
          justify-content: space-around;
          margin-bottom: 20px;
          gap: 20px;
        }

        .stat {
          text-align: center;
          flex: 1;
        }

        .stat-number {
          display: block;
          font-size: 2rem;
          font-weight: 700;
          color: #667eea;
          margin-bottom: 5px;
        }

        .stat-label {
          font-size: 0.9rem;
          color: #718096;
          font-weight: 500;
          text-transform: uppercase;
          letter-spacing: 0.5px;
        }

        .progress-bar {
          width: 100%;
          height: 8px;
          background: #e2e8f0;
          border-radius: 10px;
          overflow: hidden;
          position: relative;
        }

        .progress-fill {
          height: 100%;
          background: linear-gradient(90deg, #667eea, #764ba2);
          border-radius: 10px;
          width: 0%;
          transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);
          position: relative;
        }

        .progress-fill::after {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
          animation: shimmer 2s infinite;
        }

        @keyframes shimmer {
          0% { transform: translateX(-100%); }
          100% { transform: translateX(100%); }
        }

        .roadmap-container {
          background: rgba(255, 255, 255, 0.95);
          backdrop-filter: blur(10px);
          border-radius: 20px;
          padding: 40px;
          box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
          border: 1px solid rgba(255, 255, 255, 0.2);
          margin-bottom: 30px;
        }

        .roadmap {
          position: relative;
        }

        .roadmap::before {
          content: '';
          position: absolute;
          left: 30px;
          top: 0;
          bottom: 0;
          width: 3px;
          background: linear-gradient(180deg, #667eea, #764ba2);
          border-radius: 2px;
        }

        .step {
          position: relative;
          margin-bottom: 40px;
          padding-left: 80px;
          opacity: 0;
          transform: translateX(-30px);
          animation: slideIn 0.6s ease-out forwards;
        }

        .step:nth-child(even) {
          animation-delay: 0.1s;
        }

        .step:nth-child(odd) {
          animation-delay: 0.2s;
        }

        @keyframes slideIn {
          to {
            opacity: 1;
            transform: translateX(0);
          }
        }

        .step::before {
          content: '';
          position: absolute;
          left: -50px;
          top: 15px;
          width: 20px;
          height: 20px;
          border-radius: 50%;
          background: #e2e8f0;
          border: 4px solid #fff;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
          z-index: 2;
          transition: all 0.3s ease;
        }

        .step.completed::before {
          background: #48bb78;
          animation: pulse 0.6s ease;
        }

        .step.current::before {
          background: #667eea;
          animation: pulse 0.6s ease;
          box-shadow: 0 0 0 8px rgba(102, 126, 234, 0.2);
        }

        @keyframes pulse {
          0% { transform: scale(1); }
          50% { transform: scale(1.2); }
          100% { transform: scale(1); }
        }

        .step-card {
          background: #fff;
          border-radius: 16px;
          padding: 25px;
          box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);
          border: 1px solid #e2e8f0;
          transition: all 0.3s ease;
          cursor: pointer;
          position: relative;
          overflow: hidden;
        }

        .step-card::before {
          content: '';
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          height: 4px;
          background: linear-gradient(90deg, #667eea, #764ba2);
          transform: scaleX(0);
          transition: transform 0.3s ease;
        }

        .step-card:hover {
          transform: translateY(-5px);
          box-shadow: 0 15px 35px rgba(0, 0, 0, 0.12);
        }

        .step-card:hover::before {
          transform: scaleX(1);
        }

        .step.completed .step-card {
          background: linear-gradient(135deg, #f0fff4 0%, #e6fffa 100%);
          border-color: #48bb78;
        }

        .step.current .step-card {
          background: linear-gradient(135deg, #f7fafc 0%, #edf2f7 100%);
          border-color: #667eea;
        }

        .step-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          margin-bottom: 15px;
        }

        .step-number {
          background: linear-gradient(135deg, #667eea, #764ba2);
          color: white;
          width: 40px;
          height: 40px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          font-weight: 600;
          font-size: 1.1rem;
          box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
        }

        .step.completed .step-number {
          background: #48bb78;
        }

        .step.current .step-number {
          background: #667eea;
        }

        .step-status {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 0.9rem;
          font-weight: 500;
        }

        .status-pending {
          color: #718096;
        }

        .status-current {
          color: #667eea;
        }

        .status-completed {
          color: #48bb78;
        }

        .step-title {
          font-size: 1.4rem;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 10px;
          line-height: 1.3;
        }

        .step-description {
          color: #718096;
          margin-bottom: 15px;
          line-height: 1.5;
        }

        .step-meta {
          display: flex;
          align-items: center;
          gap: 20px;
          font-size: 0.9rem;
          color: #a0aec0;
        }

        .meta-item {
          display: flex;
          align-items: center;
          gap: 5px;
        }

        .meta-item i {
          font-size: 0.8rem;
        }

        .btn {
          padding: 12px 24px;
          border: none;
          border-radius: 12px;
          font-weight: 600;
          font-size: 0.95rem;
          cursor: pointer;
          transition: all 0.3s ease;
          display: flex;
          align-items: center;
          gap: 8px;
          text-decoration: none;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        }

        .btn-primary {
          background: linear-gradient(135deg, #667eea, #764ba2);
          color: white;
        }

        .btn-primary:hover {
          transform: translateY(-2px);
          box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3);
        }

        .btn-secondary {
          background: #fff;
          color: #667eea;
          border: 2px solid #667eea;
        }

        .btn-secondary:hover {
          background: #667eea;
          color: white;
          transform: translateY(-2px);
        }

        .modal {
          display: none;
          position: fixed;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background: rgba(0, 0, 0, 0.5);
          backdrop-filter: blur(5px);
          z-index: 1000;
          animation: fadeIn 0.3s ease;
        }

        .modal.show {
          display: flex;
          align-items: center;
          justify-content: center;
        }

        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        .modal-content {
          background: white;
          border-radius: 20px;
          max-width: 600px;
          width: 90%;
          max-height: 80vh;
          overflow-y: auto;
          box-shadow: 0 25px 50px rgba(0, 0, 0, 0.25);
          animation: slideUp 0.3s ease;
        }

        @keyframes slideUp {
          from {
            opacity: 0;
            transform: translateY(30px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }

        .modal-header {
          padding: 25px 30px 20px;
          border-bottom: 1px solid #e2e8f0;
          display: flex;
          align-items: center;
          justify-content: space-between;
        }

        .modal-header h3 {
          font-size: 1.5rem;
          font-weight: 600;
          color: #2d3748;
        }

        .modal-close {
          background: none;
          border: none;
          font-size: 1.5rem;
          color: #a0aec0;
          cursor: pointer;
          padding: 5px;
          border-radius: 50%;
          transition: all 0.3s ease;
        }

        .modal-close:hover {
          background: #f7fafc;
          color: #667eea;
        }

        .modal-body {
          padding: 30px;
        }

        .detail-section {
          margin-bottom: 25px;
        }

        .detail-section h4 {
          font-size: 1.1rem;
          font-weight: 600;
          color: #2d3748;
          margin-bottom: 10px;
        }

        .detail-section p {
          color: #718096;
          line-height: 1.6;
        }

        .detail-section ul {
          list-style: none;
          padding: 0;
        }

        .detail-section li {
          padding: 8px 0;
          color: #718096;
          display: flex;
          align-items: center;
          gap: 10px;
        }

        .detail-section li::before {
          content: '→';
          color: #667eea;
          font-weight: bold;
        }

        .modal-footer {
          padding: 20px 30px 30px;
          border-top: 1px solid #e2e8f0;
        }

        .controls {
          display: flex;
          justify-content: center;
          gap: 15px;
          margin-top: 30px;
        }

        .back-button {
          position: fixed;
          top: 20px;
          left: 20px;
          z-index: 100;
        }
      `}</style>

      <div className="min-h-screen">
        {/* Back Button */}
        <div className="back-button">
          <button
            onClick={() => navigate('/companies')}
            className="btn btn-secondary"
          >
            <i className="fas fa-arrow-left"></i>
            Back to Companies
          </button>
        </div>

        <div className="container">
          {/* Header */}
          <header className="header">
            <div className="header-content">
              <h1 className="title">
                <i className="fas fa-graduation-cap"></i>
                {roadmapData?.roadmapTitle || "Skill Development Roadmap"}
              </h1>
              <p className="subtitle">Your personalized learning journey</p>
              
              {roadmapData && roadmapData.company && (
                <div className="mb-4 p-4 bg-blue-50 rounded-lg">
                  <div className="flex items-center justify-center gap-4">
                    <div>
                      <h3 className="font-semibold text-blue-900">Company: {roadmapData.company.name}</h3>
                      {roadmapData.candidate && (
                        <p className="text-blue-700">Candidate: {roadmapData.candidate.name}</p>
                      )}
                    </div>
                  </div>
                </div>
              )}
              
              <p className="text-gray-600 mb-6">
                {roadmapData && roadmapData.summary 
                  ? roadmapData.summary 
                  : "Your personalized learning journey to meet company requirements"
                }
              </p>
              
              {/* Progress Overview */}
              <div className="progress-overview">
                <div className="progress-stats">
                  <div className="stat">
                    <span className="stat-number">{completedCount}</span>
                    <span className="stat-label">Completed</span>
                  </div>
                  <div className="stat">
                    <span className="stat-number">{totalSteps}</span>
                    <span className="stat-label">Total Steps</span>
                  </div>
                  <div className="stat">
                    <span className="stat-number">{progressPercentage}%</span>
                    <span className="stat-label">Progress</span>
                  </div>
                </div>
                <div className="progress-bar">
                  <div 
                    className="progress-fill"
                    style={{ width: `${progressPercentage}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </header>

          {/* Roadmap Container */}
          <main className="roadmap-container">
            <div className="roadmap">
              {steps.map((step, index) => {
                const status = getStepStatus(step, index);
                return (
                  <div key={step.id} className={`step ${status}`}>
                    <div className="step-card" onClick={() => showStepDetails(step)}>
                      <div className="step-header">
                        <div className="step-number">{step.id}</div>
                        <div className={`step-status ${status}`}>
                          <i className={getStatusIcon(status)}></i>
                          <span>{getStatusText(status)}</span>
                        </div>
                      </div>
                      
                      <h3 className="step-title">{step.title}</h3>
                      <p className="step-description">{step.description}</p>
                      
                      <div className="step-meta">
                        <div className="meta-item">
                          <i className="fas fa-clock"></i>
                          <span>{step.duration}</span>
                        </div>
                        <div className="meta-item">
                          <i className="fas fa-tag"></i>
                          <span>{step.category}</span>
                        </div>
                        <div className="meta-item">
                          <i className="fas fa-book"></i>
                          <span>{step.resources.length} resources</span>
                        </div>
                        <div className="meta-item">
                          <i className="fas fa-star"></i>
                          <span>{Math.round(step.relevance * 100)}% relevance</span>
                        </div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </main>

          {/* Controls */}
          <div className="controls">
            <button
              onClick={resetProgress}
              className="btn btn-secondary"
            >
              <i className="fas fa-redo"></i>
              Reset Progress
            </button>
            <button
              onClick={exportProgress}
              className="btn btn-primary"
            >
              <i className="fas fa-download"></i>
              Export Progress
            </button>
          </div>
        </div>

        {/* Step Details Modal */}
        {showModal && selectedStep && (
          <div className="modal show">
            <div className="modal-content">
              <div className="modal-header">
                <h3>{selectedStep.title}</h3>
                <button
                  className="modal-close"
                  onClick={() => setShowModal(false)}
                >
                  <i className="fas fa-times"></i>
                </button>
              </div>
              
              <div className="modal-body">
                <div className="step-details">
                  <div className="detail-section">
                    <h4>Description</h4>
                    <p>{selectedStep.description}</p>
                  </div>
                  
                  <div className="detail-section">
                    <h4>Resources</h4>
                    <ul>
                      {selectedStep.resources.map((resource, index) => (
                        <li key={index}>
                          <a 
                            href={resource.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:text-blue-800 underline"
                          >
                            {resource.title} ({resource.provider})
                          </a>
                        </li>
                      ))}
                    </ul>
                  </div>
                  
                  <div className="detail-section">
                    <h4>Estimated Time</h4>
                    <p>{selectedStep.duration}</p>
                  </div>
                </div>
              </div>
              
              <div className="modal-footer">
                {completedSteps.has(selectedStep.id) ? (
                  <button
                    disabled
                    className="btn btn-primary"
                    style={{ opacity: 0.6, cursor: 'not-allowed' }}
                  >
                    <i className="fas fa-check"></i>
                    Already Completed
                  </button>
                ) : (
                  <button
                    onClick={() => markStepComplete(selectedStep.id)}
                    className="btn btn-primary"
                  >
                    <i className="fas fa-check"></i>
                    Mark as Complete
                  </button>
                )}
              </div>
            </div>
          </div>
        )}
      </div>
    </>
  );
};

export default RoadmapPage;
