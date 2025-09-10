import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import VoiceRecorder from './VoiceRecorder';
import TextToSpeech from './TextToSpeech';

const API_BASE_URL = 'http://localhost:8001';

const BotChat = ({ isOpen, onClose, userProfile }) => {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [conversationId, setConversationId] = useState(null);
  const [showDisputeForm, setShowDisputeForm] = useState(false);
  const [showVoiceRecorder, setShowVoiceRecorder] = useState(false);
  const [language, setLanguage] = useState('en');
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (isOpen && messages.length === 0) {
      // Add welcome message
      setMessages([{
        id: 'welcome',
        type: 'bot',
        content: 'Hello! I\'m your AI assistant. I can help you with questions about your application, test results, or assist with disputes. How can I help you today?',
        timestamp: new Date().toISOString()
      }]);
    }
  }, [isOpen]);

  const sendMessage = async () => {
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputMessage,
      timestamp: new Date().toISOString()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputMessage('');
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/chat`, {
        user_id: userProfile?.user_id || 'default_user',
        message: inputMessage,
        conversation_id: conversationId,
        language: 'en'
      });

      const botResponse = response.data.response;
      const newConversationId = response.data.conversation_id;

      if (!conversationId) {
        setConversationId(newConversationId);
      }

      const botMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: botResponse.summary,
        responseType: botResponse.response_type,
        reasons: botResponse.reasons || [],
        actions: botResponse.actions || [],
        provenance: botResponse.provenance || [],
        timestamp: new Date().toISOString()
      };

      setMessages(prev => [...prev, botMessage]);

    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        id: Date.now() + 1,
        type: 'bot',
        content: 'Sorry, I encountered an error. Please try again or contact support.',
        timestamp: new Date().toISOString()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const handleDisputeAction = () => {
    setShowDisputeForm(true);
  };

  const handleEscalationAction = () => {
    // Handle escalation
    const escalationMessage = {
      id: Date.now(),
      type: 'user',
      content: 'I would like to speak to a human reviewer',
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, escalationMessage]);
    sendMessage();
  };

  const handleVoiceTranscript = (transcript) => {
    setInputMessage(transcript);
    setShowVoiceRecorder(false);
  };

  const handleVoiceError = (error) => {
    console.error('Voice recording error:', error);
    setShowVoiceRecorder(false);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl w-full max-w-4xl h-[80vh] flex flex-col shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 bg-blue-500 rounded-full flex items-center justify-center">
              <span className="text-white font-bold text-lg">🤖</span>
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-800">Help & Disputes</h2>
              <p className="text-sm text-gray-500">AI Assistant</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Chat Area */}
        <div className="flex-1 flex overflow-hidden">
          {/* Messages */}
          <div className="flex-1 flex flex-col">
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {messages.map((message) => (
                <div
                  key={message.id}
                  className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
                >
                  <div
                    className={`max-w-[70%] rounded-2xl px-4 py-3 ${
                      message.type === 'user'
                        ? 'bg-blue-500 text-white'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    <p className="text-sm">{message.content}</p>
                    
                    {/* Show actions for bot messages */}
                    {message.type === 'bot' && message.actions && message.actions.length > 0 && (
                      <div className="mt-3 space-y-2">
                        {message.actions.map((action, index) => (
                          <button
                            key={index}
                            onClick={() => {
                              if (action.action === 'submit_dispute') {
                                handleDisputeAction();
                              } else if (action.action === 'escalate_to_human') {
                                handleEscalationAction();
                              }
                            }}
                            className="block w-full text-left px-3 py-2 bg-white bg-opacity-20 rounded-lg text-xs hover:bg-opacity-30 transition-colors"
                          >
                            {action.details}
                          </button>
                        ))}
                      </div>
                    )}

                    {/* Show provenance for bot messages */}
                    {message.type === 'bot' && message.provenance && message.provenance.length > 0 && (
                      <div className="mt-2 text-xs opacity-75">
                        <details>
                          <summary className="cursor-pointer">Sources</summary>
                          <div className="mt-1 space-y-1">
                            {message.provenance.map((source, index) => (
                              <div key={index} className="text-xs">
                                {source.doc_title} ({source.last_updated})
                              </div>
                            ))}
                          </div>
                        </details>
                      </div>
                    )}

                    {/* Text-to-Speech for bot messages */}
                    {message.type === 'bot' && (
                      <div className="mt-2">
                        <TextToSpeech text={message.content} language={language} />
                      </div>
                    )}
                  </div>
                </div>
              ))}
              
              {isLoading && (
                <div className="flex justify-start">
                  <div className="bg-gray-100 rounded-2xl px-4 py-3">
                    <div className="flex space-x-1">
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                      <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                    </div>
                  </div>
                </div>
              )}
              
              <div ref={messagesEndRef} />
            </div>

            {/* Input Area */}
            <div className="border-t border-gray-200 p-4">
              {/* Voice Recorder */}
              {showVoiceRecorder && (
                <div className="mb-4 p-4 bg-gray-50 rounded-lg">
                  <VoiceRecorder
                    onTranscript={handleVoiceTranscript}
                    onError={handleVoiceError}
                    language={language}
                  />
                </div>
              )}
              
              <div className="flex space-x-3">
                <input
                  type="text"
                  value={inputMessage}
                  onChange={(e) => setInputMessage(e.target.value)}
                  onKeyPress={handleKeyPress}
                  placeholder="Type your message..."
                  className="flex-1 px-4 py-3 border border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  disabled={isLoading}
                />
                
                {/* Voice Button */}
                <button
                  onClick={() => setShowVoiceRecorder(!showVoiceRecorder)}
                  className={`px-3 py-3 rounded-xl transition-colors ${
                    showVoiceRecorder 
                      ? 'bg-red-500 text-white hover:bg-red-600' 
                      : 'bg-gray-200 text-gray-600 hover:bg-gray-300'
                  }`}
                  title="Voice Input"
                >
                  <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 24 24">
                    <path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/>
                    <path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/>
                  </svg>
                </button>
                
                <button
                  onClick={sendMessage}
                  disabled={!inputMessage.trim() || isLoading}
                  className="px-6 py-3 bg-blue-500 text-white rounded-xl hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Send
                </button>
              </div>
              
              {/* Language Selection */}
              <div className="mt-2 flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <label className="text-xs text-gray-500">Language:</label>
                  <select
                    value={language}
                    onChange={(e) => setLanguage(e.target.value)}
                    className="text-xs border border-gray-300 rounded px-2 py-1"
                  >
                    <option value="en">English</option>
                    <option value="hi">Hindi</option>
                    <option value="es">Spanish</option>
                    <option value="fr">French</option>
                  </select>
                </div>
                
                <div className="text-xs text-gray-500">
                  💡 Tip: Use voice input for faster communication
                </div>
              </div>
            </div>
          </div>

          {/* Context Panel */}
          <div className="w-80 border-l border-gray-200 bg-gray-50 p-6">
            <h3 className="text-lg font-semibold text-gray-800 mb-4">Your Information</h3>
            
            {userProfile ? (
              <div className="space-y-4">
                <div>
                  <h4 className="font-medium text-gray-700">Unique Skills</h4>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {userProfile.unique_skills?.map((skill, index) => (
                      <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                        {skill}
                      </span>
                    )) || <span className="text-gray-500 text-sm">No skills data available</span>}
                  </div>
                </div>

                <div>
                  <h4 className="font-medium text-gray-700">Performance</h4>
                  <div className="mt-2 text-sm text-gray-600">
                    {userProfile.performance_breakdown ? (
                      <div>
                        <div>Overall Score: {userProfile.performance_breakdown.overall_score || 'N/A'}</div>
                        <div>Percentile: {userProfile.performance_breakdown.percentile || 'N/A'}</div>
                      </div>
                    ) : (
                      <span>No performance data available</span>
                    )}
                  </div>
                </div>

                <div className="pt-4 border-t border-gray-200">
                  <h4 className="font-medium text-gray-700 mb-3">Quick Actions</h4>
                  <div className="space-y-2">
                    <button
                      onClick={handleDisputeAction}
                      className="w-full px-4 py-2 bg-red-100 text-red-700 rounded-lg hover:bg-red-200 transition-colors text-sm"
                    >
                      Raise Dispute
                    </button>
                    <button
                      onClick={handleEscalationAction}
                      className="w-full px-4 py-2 bg-yellow-100 text-yellow-700 rounded-lg hover:bg-yellow-200 transition-colors text-sm"
                    >
                      Request Human Review
                    </button>
                    <button className="w-full px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors text-sm">
                      Download Transcript
                    </button>
                  </div>
                </div>
              </div>
            ) : (
              <div className="text-center text-gray-500">
                <p className="text-sm">No profile data available</p>
                <p className="text-xs mt-2">Upload your resume to get personalized assistance</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default BotChat;
