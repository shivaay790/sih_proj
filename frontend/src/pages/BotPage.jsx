import React, { useState, useEffect } from 'react';
import BotChat from '../components/BotChat';
import DisputeForm from '../components/DisputeForm';
import BotFloatingBubble from '../components/BotFloatingBubble';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8001';

const BotPage = () => {
  const [isChatOpen, setIsChatOpen] = useState(false);
  const [isDisputeFormOpen, setIsDisputeFormOpen] = useState(false);
  const [userProfile, setUserProfile] = useState(null);
  const [unreadCount, setUnreadCount] = useState(0);
  const [lastMessage, setLastMessage] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Load user profile
    loadUserProfile();
  }, []);

  const loadUserProfile = async () => {
    try {
      // In a real app, this would get the actual user ID from authentication
      const userId = 'default_user';
      const response = await axios.get(`${API_BASE_URL}/profile/${userId}`);
      setUserProfile(response.data);
    } catch (error) {
      console.log('No profile found, using default');
      // Create a default profile for demo
      setUserProfile({
        user_id: 'default_user',
        consent_level: 'basic',
        unique_skills: ['Python', 'Machine Learning', 'Data Analysis'],
        performance_breakdown: {
          overall_score: 85,
          percentile: 78
        }
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleChatOpen = () => {
    setIsChatOpen(true);
    setUnreadCount(0); // Clear unread count when opening
  };

  const handleChatClose = () => {
    setIsChatOpen(false);
  };

  const handleDisputeFormOpen = () => {
    setIsDisputeFormOpen(true);
  };

  const handleDisputeFormClose = () => {
    setIsDisputeFormOpen(false);
  };

  const handleDisputeCreated = (disputeData) => {
    console.log('Dispute created:', disputeData);
    // You could show a success message or redirect
    alert(`Dispute ticket created successfully! Ticket ID: ${disputeData.ticket_id.substring(0, 8)}`);
  };

  const handleNewMessage = (message) => {
    if (!isChatOpen) {
      setUnreadCount(prev => prev + 1);
      setLastMessage(message);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-blue-500 border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
          <p className="text-gray-600">Loading AI Assistant...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center space-x-4">
              <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center">
                <span className="text-white font-bold text-lg">🤖</span>
              </div>
              <div>
                <h1 className="text-xl font-semibold text-gray-800">AI Assistant</h1>
                <p className="text-sm text-gray-500">Help & Disputes</p>
              </div>
            </div>
            
            <div className="flex items-center space-x-4">
              {/* User Profile Info */}
              {userProfile && (
                <div className="text-right">
                  <p className="text-sm font-medium text-gray-800">
                    User ID: {userProfile.user_id}
                  </p>
                  <p className="text-xs text-gray-500">
                    Consent: {userProfile.consent_level}
                  </p>
                </div>
              )}
              
              {/* Open Chat Button */}
              <button
                onClick={handleChatOpen}
                className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center space-x-2"
              >
                <span>Open Chat</span>
                {unreadCount > 0 && (
                  <div className="w-5 h-5 bg-red-500 rounded-full flex items-center justify-center">
                    <span className="text-white text-xs font-bold">
                      {unreadCount > 9 ? '9+' : unreadCount}
                    </span>
                  </div>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* User Profile Card */}
          <div className="lg:col-span-1">
            <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">Your Profile</h2>
              
              {userProfile ? (
                <div className="space-y-4">
                  <div>
                    <h3 className="font-medium text-gray-700 mb-2">Unique Skills</h3>
                    <div className="flex flex-wrap gap-2">
                      {userProfile.unique_skills?.map((skill, index) => (
                        <span key={index} className="px-3 py-1 bg-blue-100 text-blue-800 text-sm rounded-full">
                          {skill}
                        </span>
                      )) || <span className="text-gray-500 text-sm">No skills data</span>}
                    </div>
                  </div>

                  <div>
                    <h3 className="font-medium text-gray-700 mb-2">Performance</h3>
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Overall Score:</span>
                        <span className="font-medium">{userProfile.performance_breakdown?.overall_score || 'N/A'}</span>
                      </div>
                      <div className="flex justify-between text-sm">
                        <span className="text-gray-600">Percentile:</span>
                        <span className="font-medium">{userProfile.performance_breakdown?.percentile || 'N/A'}</span>
                      </div>
                    </div>
                  </div>

                  <div className="pt-4 border-t border-gray-200">
                    <h3 className="font-medium text-gray-700 mb-3">Quick Actions</h3>
                    <div className="space-y-2">
                      <button
                        onClick={handleDisputeFormOpen}
                        className="w-full px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors text-sm"
                      >
                        Raise Dispute
                      </button>
                      <button
                        onClick={handleChatOpen}
                        className="w-full px-4 py-2 bg-blue-100 text-blue-700 rounded-lg hover:bg-blue-200 transition-colors text-sm"
                      >
                        Ask Question
                      </button>
                    </div>
                  </div>
                </div>
              ) : (
                <div className="text-center text-gray-500">
                  <p className="text-sm">No profile data available</p>
                </div>
              )}
            </div>
          </div>

          {/* Main Content Area */}
          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl shadow-sm border border-gray-200 p-6">
              <h2 className="text-lg font-semibold text-gray-800 mb-4">How can I help you?</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="p-4 border border-gray-200 rounded-lg hover:border-blue-300 transition-colors cursor-pointer"
                     onClick={handleChatOpen}>
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                      <span className="text-blue-600 text-lg">💬</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Ask Questions</h3>
                      <p className="text-sm text-gray-500">Get help with your application or test results</p>
                    </div>
                  </div>
                </div>

                <div className="p-4 border border-gray-200 rounded-lg hover:border-red-300 transition-colors cursor-pointer"
                     onClick={handleDisputeFormOpen}>
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-red-100 rounded-full flex items-center justify-center">
                      <span className="text-red-600 text-lg">⚖️</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Raise Dispute</h3>
                      <p className="text-sm text-gray-500">Submit a formal dispute for review</p>
                    </div>
                  </div>
                </div>

                <div className="p-4 border border-gray-200 rounded-lg hover:border-yellow-300 transition-colors cursor-pointer">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-yellow-100 rounded-full flex items-center justify-center">
                      <span className="text-yellow-600 text-lg">👥</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Human Review</h3>
                      <p className="text-sm text-gray-500">Request assistance from a human reviewer</p>
                    </div>
                  </div>
                </div>

                <div className="p-4 border border-gray-200 rounded-lg hover:border-green-300 transition-colors cursor-pointer">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center">
                      <span className="text-green-600 text-lg">📄</span>
                    </div>
                    <div>
                      <h3 className="font-medium text-gray-800">Download Transcript</h3>
                      <p className="text-sm text-gray-500">Get a copy of your conversation history</p>
                    </div>
                  </div>
                </div>
              </div>

              {/* FAQ Section */}
              <div className="mt-8">
                <h3 className="font-medium text-gray-800 mb-4">Frequently Asked Questions</h3>
                <div className="space-y-3">
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <h4 className="font-medium text-gray-700 text-sm">How long does it take to resolve a dispute?</h4>
                    <p className="text-xs text-gray-500 mt-1">Standard disputes are reviewed within 48 hours, urgent cases within 8 hours.</p>
                  </div>
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <h4 className="font-medium text-gray-700 text-sm">What information do I need for a dispute?</h4>
                    <p className="text-xs text-gray-500 mt-1">Provide your candidate ID, test results, and detailed description of the issue.</p>
                  </div>
                  <div className="p-3 bg-gray-50 rounded-lg">
                    <h4 className="font-medium text-gray-700 text-sm">Can I appeal a dispute decision?</h4>
                    <p className="text-xs text-gray-500 mt-1">Yes, you can request a second review if you disagree with the initial decision.</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Chat Modal */}
      <BotChat
        isOpen={isChatOpen}
        onClose={handleChatClose}
        userProfile={userProfile}
      />

      {/* Dispute Form Modal */}
      <DisputeForm
        isOpen={isDisputeFormOpen}
        onClose={handleDisputeFormClose}
        userProfile={userProfile}
        onDisputeCreated={handleDisputeCreated}
      />

      {/* Floating Bubble */}
      <BotFloatingBubble
        onOpen={handleChatOpen}
        unreadCount={unreadCount}
        lastMessage={lastMessage}
      />
    </div>
  );
};

export default BotPage;
