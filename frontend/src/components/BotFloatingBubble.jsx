import React, { useState, useEffect } from 'react';

const BotFloatingBubble = ({ onOpen, unreadCount = 0, lastMessage = null }) => {
  const [isVisible, setIsVisible] = useState(true);
  const [showPreview, setShowPreview] = useState(false);

  // Hide bubble when document is hidden (user navigated away)
  useEffect(() => {
    const handleVisibilityChange = () => {
      setIsVisible(!document.hidden);
    };

    document.addEventListener('visibilitychange', handleVisibilityChange);
    return () => document.removeEventListener('visibilitychange', handleVisibilityChange);
  }, []);

  if (!isVisible) return null;

  return (
    <div className="fixed bottom-6 right-6 z-40">
      {/* Preview Tooltip */}
      {showPreview && lastMessage && (
        <div className="absolute bottom-16 right-0 w-80 bg-white rounded-lg shadow-lg border border-gray-200 p-4 mb-2">
          <div className="flex items-start space-x-3">
            <div className="w-8 h-8 bg-blue-500 rounded-full flex items-center justify-center flex-shrink-0">
              <span className="text-white text-sm">🤖</span>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-800">AI Assistant</p>
              <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                {lastMessage.length > 100 ? `${lastMessage.substring(0, 100)}...` : lastMessage}
              </p>
              <button
                onClick={onOpen}
                className="mt-2 text-xs bg-blue-500 text-white px-3 py-1 rounded-full hover:bg-blue-600 transition-colors"
              >
                Open Help
              </button>
            </div>
          </div>
          {/* Arrow */}
          <div className="absolute bottom-0 right-4 transform translate-y-full">
            <div className="w-0 h-0 border-l-4 border-r-4 border-t-4 border-transparent border-t-white"></div>
          </div>
        </div>
      )}

      {/* Floating Bubble */}
      <div
        className="relative cursor-pointer"
        onClick={onOpen}
        onMouseEnter={() => setShowPreview(true)}
        onMouseLeave={() => setShowPreview(false)}
        role="button"
        tabIndex={0}
        aria-label="Open AI Assistant"
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            onOpen();
          }
        }}
      >
        {/* Main Bubble */}
        <div className="w-14 h-14 bg-blue-500 rounded-full shadow-lg hover:shadow-xl transition-all duration-300 hover:scale-110 flex items-center justify-center">
          <span className="text-white text-xl">🤖</span>
        </div>

        {/* Unread Badge */}
        {unreadCount > 0 && (
          <div className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 rounded-full flex items-center justify-center">
            <span className="text-white text-xs font-bold">
              {unreadCount > 9 ? '9+' : unreadCount}
            </span>
          </div>
        )}

        {/* Pulse Animation for New Messages */}
        {unreadCount > 0 && (
          <div className="absolute inset-0 w-14 h-14 bg-blue-500 rounded-full animate-ping opacity-20"></div>
        )}
      </div>

      {/* Mobile Bottom Tab (for mobile devices) */}
      <div className="md:hidden fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 p-2">
        <button
          onClick={onOpen}
          className="w-full flex items-center justify-center space-x-2 py-3 px-4 bg-blue-50 rounded-lg hover:bg-blue-100 transition-colors"
        >
          <span className="text-blue-500 text-lg">🤖</span>
          <span className="text-blue-700 font-medium">Help & Disputes</span>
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
  );
};

export default BotFloatingBubble;
