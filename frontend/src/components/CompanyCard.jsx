import React from 'react';

const CompanyCard = ({ company, onApply }) => {
  const isMinistry = company.name === 'Ministry of Education' || company.name === 'Ministry of Technology';
  
  // Function to get company logo based on company name
  const getCompanyLogo = (companyName) => {
    const logoMap = {
      'Google': '/assets/google.png',
      'Microsoft': '/assets/microsoft.png',
      'Amazon': '/assets/amazon.png',
      'Apple': '/assets/apple.png',
      'Meta': '/assets/meta.png',
      'Netflix': '/assets/netflix.png',
      'Tesla': '/assets/tesla.png',
      'Airbnb': '/assets/airbnb.png',
      'Spotify': '/assets/spotify.png',
      'Twitter': '/assets/twitter.png'
    };

    const logoPath = logoMap[companyName];
    
    if (logoPath) {
      return (
        <div className="relative">
          <img 
            src={logoPath} 
            alt={companyName} 
            className="w-12 h-12 object-contain rounded-full"
            onError={(e) => {
              // Hide the image and show fallback
              e.target.style.display = 'none';
              const fallback = e.target.nextElementSibling;
              if (fallback) fallback.style.display = 'flex';
            }}
          />
          {/* Fallback div - hidden by default */}
          <div 
            className={`w-12 h-12 rounded-full flex items-center justify-center text-white font-bold text-lg ${
              isMinistry ? 'bg-white text-orange-600' : 'bg-white text-blue-600'
            }`}
            style={{ display: 'none' }}
          >
            {companyName.charAt(0)}
          </div>
        </div>
      );
    }
    
    // Fallback to first letter for companies not in the map
    return (
      <div className={`w-12 h-12 rounded-full flex items-center justify-center text-white font-bold text-lg ${
        isMinistry ? 'bg-white text-orange-600' : 'bg-white text-blue-600'
      }`}>
        {companyName.charAt(0)}
      </div>
    );
  };
  
  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 border border-gray-200 overflow-hidden">
      {/* Department Header */}
      <div className={`p-4 ${isMinistry ? 'bg-gradient-to-r from-orange-500 to-green-600' : 'bg-gradient-to-r from-blue-600 to-blue-700'}`}>
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {/* Department Logo */}
            <div className="w-12 h-12 rounded-full flex items-center justify-center overflow-hidden">
              {getCompanyLogo(company.name)}
            </div>
            <div>
              <h3 className="text-white font-semibold">
                {company.name}
              </h3>
              <p className="text-white text-sm opacity-90">
                {isMinistry ? 'Central Ministry' : 'Government Department'}
              </p>
            </div>
          </div>
          {isMinistry && (
            <div className="bg-white bg-opacity-20 rounded-full px-3 py-1">
              <span className="text-white text-xs font-medium">Priority</span>
            </div>
          )}
        </div>
      </div>

      {/* Department Details */}
      <div className="p-4">
        <div className="space-y-3">
          {/* Sector */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              {isMinistry ? 'Central Government' : 'Government Department'}
            </span>
          </div>

          {/* Location */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              Pan India
            </span>
          </div>

          {/* Internship Type */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              Government Internship
            </span>
          </div>
        </div>

        {/* Apply Button */}
        <div className="mt-6">
          <button
            onClick={onApply}
            className={`w-full py-2 px-4 rounded-lg font-medium transition-colors ${
              isMinistry
                ? 'bg-gradient-to-r from-orange-500 to-green-600 text-white hover:from-orange-600 hover:to-green-700'
                : 'bg-blue-600 text-white hover:bg-blue-700'
            }`}
          >
            Apply for Internship
          </button>
        </div>

        {/* Additional Info */}
        <div className="mt-4 pt-4 border-t border-gray-100">
          <div className="flex justify-between text-xs text-gray-500">
            <span>Status: Active</span>
            <span>Deadline: Open</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CompanyCard;