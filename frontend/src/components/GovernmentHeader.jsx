import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';
import GovernmentLogo from './GovernmentLogo';

const GovernmentHeader = () => {
  const navigate = useNavigate();
  const { user, isAuthenticated, logout } = useAuth();

  const handleLogin = () => {
    navigate('/auth');
  };

  const handleLogout = () => {
    logout();
    navigate('/');
  };

  const getInitials = (firstName, lastName) => {
    return `${firstName?.charAt(0) || ''}${lastName?.charAt(0) || ''}`.toUpperCase();
  };

  return (
    <header className="bg-white shadow-lg border-b-4 border-blue-600">
      {/* Top Banner */}
      <div 
        className="text-white py-2 relative"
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
        <div className="container mx-auto px-4">
          <div className="flex justify-between items-center text-sm">
            <div className="flex items-center space-x-4">
              <span>Government of India</span>
              <span className="hidden md:inline">|</span>
              <span className="hidden md:inline">Ministry of Education</span>
            </div>
            <div className="flex items-center space-x-4">
              {/* Accessibility options removed */}
            </div>
          </div>
        </div>
        </div>
      </div>

      {/* Main Header */}
      <div className="container mx-auto px-4 py-2">
        <div className="flex items-center justify-between min-h-[80px] p-0">
          {/* Left Section - Images */}
          <div className="flex items-center space-x-4">
            <div className="flex-shrink-0">
              <img 
                src="/assets/image.png" 
                alt="Emblem of India" 
                className="h-20 w-20 object-contain"
                onError={(e) => {
                  e.target.style.display = 'none';
                }}
              />
            </div>
            <div className="flex-shrink-0">
              <img 
                src="/assets/image_copy.png" 
                alt="Indian Flag" 
                className="h-16 w-20 object-contain"
                onError={(e) => {
                  e.target.style.display = 'none';
                }}
              />
            </div>
          </div>

          {/* Center Section - Title and Ministry Info with Flag */}
          <div className="flex-1 flex items-center justify-center space-x-6 px-8">
            <div className="text-center">
              <h1 className="text-2xl font-bold mb-1 flex items-center justify-center space-x-2">
                <span className="text-gray-800">Intern</span>
                <div className="flex items-center">
                  <img 
                    src="/assets/logo.png" 
                    alt="InternSathi Logo" 
                    className="h-8 w-8 object-contain"
                    onError={(e) => {
                      e.target.style.display = 'none';
                    }}
                  />
                </div>
                <span className="text-gray-800">Saathi</span>
              </h1>
              <p className="text-sm text-gray-600">
                Ministry of Education, Government of India
              </p>
            </div>
            <div className="flex-shrink-0">
              <img 
                src="/assets/image_copy_2.png" 
                alt="Government Flag" 
                className="h-12 w-16 object-contain"
                onError={(e) => {
                  e.target.style.display = 'none';
                }}
              />
            </div>
          </div>

          {/* Right Section - Language Only */}
          <div className="flex items-center space-x-4 flex-shrink-0">
            <div className="hidden lg:flex items-center space-x-2">
              <select className="border border-gray-300 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option value="en">English</option>
                <option value="hi">हिन्दी</option>
                <option value="ta">தமிழ்</option>
                <option value="te">తెలుగు</option>
                <option value="bn">বাংলা</option>
              </select>
            </div>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="bg-gray-50 border-t border-gray-200">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between">
            <ul className="flex space-x-8 py-3">
              <li>
                <a href="/" className="text-gray-700 hover:text-blue-600 font-medium transition-colors">
                  Home
                </a>
              </li>
              <li>
                <a href="/companies" className="text-gray-700 hover:text-blue-600 font-medium transition-colors">
                  Government Departments
                </a>
              </li>
              <li>
                <a href="/roadmap" className="text-gray-700 hover:text-blue-600 font-medium transition-colors">
                  Roadmap
                </a>
              </li>
              <li>
                <a href="/bot" className="text-gray-700 hover:text-blue-600 font-medium transition-colors">
                  Contact Support
                </a>
              </li>
            </ul>
            <div className="flex items-center space-x-4">
              {isAuthenticated ? (
                <div className="flex items-center space-x-4">
                  <button
                    onClick={() => navigate('/dashboard')}
                    className="flex items-center space-x-2 text-gray-700 hover:text-gray-900"
                  >
                    <div className="bg-blue-500 text-white rounded-full w-8 h-8 flex items-center justify-center text-sm font-bold">
                      {getInitials(user?.profile?.firstName, user?.profile?.lastName)}
                    </div>
                    <span className="hidden md:block text-sm font-medium">
                      {user?.profile?.firstName}
                    </span>
                  </button>
                  <button
                    onClick={handleLogout}
                    className="text-red-600 hover:text-red-700 font-medium text-sm"
                  >
                    Logout
                  </button>
                </div>
              ) : (
                <>
                  <button
                    onClick={handleLogin}
                    className="text-blue-600 hover:text-blue-700 font-medium text-sm"
                  >
                    Login
                  </button>
                  <button
                    onClick={handleLogin}
                    className="bg-blue-600 text-white px-4 py-2 rounded text-sm hover:bg-blue-700 transition-colors"
                  >
                    Register
                  </button>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>
    </header>
  );
};

export default GovernmentHeader;