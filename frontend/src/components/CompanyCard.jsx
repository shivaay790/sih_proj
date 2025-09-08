import React from 'react'

const CompanyCard = ({ company, onApply }) => {
  const getCompanyColor = (companyName) => {
    const colors = {
      'Google': 'from-blue-500 to-red-500',
      'Microsoft': 'from-blue-600 to-green-500',
      'Amazon': 'from-orange-400 to-yellow-500',
      'Apple': 'from-gray-600 to-gray-800',
      'Meta': 'from-blue-600 to-purple-600',
      'Netflix': 'from-red-600 to-red-800',
      'Tesla': 'from-red-500 to-gray-600',
      'Uber': 'from-black to-gray-700',
      'Airbnb': 'from-pink-500 to-red-500',
      'Spotify': 'from-green-500 to-green-700',
      'Twitter': 'from-blue-400 to-blue-600'
    }
    return colors[companyName] || 'from-gray-400 to-gray-600'
  }

  const getCompanyIcon = (companyName) => {
    // Simple text-based icons for each company
    const icons = {
      'Google': 'G',
      'Microsoft': 'M',
      'Amazon': 'A',
      'Apple': '🍎',
      'Meta': 'M',
      'Netflix': 'N',
      'Tesla': 'T',
      'Uber': 'U',
      'Airbnb': 'A',
      'Spotify': 'S',
      'Twitter': 'T'
    }
    return icons[companyName] || '?'
  }

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 overflow-hidden">
      {/* Company Header with Gradient */}
      <div className={`h-24 bg-gradient-to-r ${getCompanyColor(company.name)} flex items-center justify-center`}>
        <div className="text-white text-3xl font-bold">
          {getCompanyIcon(company.name)}
        </div>
      </div>
      
      {/* Company Info */}
      <div className="p-6">
        <h3 className="text-xl font-semibold text-gray-900 mb-2">
          {company.name}
        </h3>
        
        {company.is_google && (
          <div className="mb-4">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
              Featured
            </span>
          </div>
        )}
        
        <p className="text-gray-600 text-sm mb-4">
          {company.is_google 
            ? "Leading technology company with innovative solutions"
            : "Exciting opportunities in technology and innovation"
          }
        </p>
        
        <button
          onClick={onApply}
          className={`w-full py-2 px-4 rounded-md font-medium transition-colors ${
            company.is_google
              ? 'bg-primary-600 hover:bg-primary-700 text-white'
              : 'bg-gray-200 hover:bg-gray-300 text-gray-700'
          }`}
        >
          {company.is_google ? 'Apply Now' : 'Apply'}
        </button>
      </div>
    </div>
  )
}

export default CompanyCard
