import React from 'react';

const CompanyCard = ({ company, onApply }) => {
  // Get company name from either 'name' or 'company_name' field
  const companyName = company.name || company.company_name;
  const isGovernment = company.is_government || companyName.includes('Ministry') || companyName.includes('GAIL');
  const isGoogle = company.is_google || companyName.includes('Google');
  
  // Function to get company logo
  const getCompanyLogo = () => {
    // First check if logo is provided in company data
    if (company.logo) {
      return (
        <div className="relative">
          <img 
            src={company.logo} 
            alt={companyName} 
            className="w-12 h-12 object-contain rounded-lg"
            onError={(e) => {
              // Hide the image and show fallback
              e.target.style.display = 'none';
              const fallback = e.target.nextElementSibling;
              if (fallback) fallback.style.display = 'flex';
            }}
          />
          {/* Fallback div - hidden by default */}
          <div 
            className={`w-12 h-12 rounded-lg flex items-center justify-center text-white font-bold text-lg ${
              isGovernment ? 'bg-orange-600' : 'bg-blue-600'
            }`}
            style={{ display: 'none' }}
          >
            {companyName.charAt(0)}
          </div>
        </div>
      );
    }
    
    // Fallback to first letter
    return (
      <div className={`w-12 h-12 rounded-lg flex items-center justify-center text-white font-bold text-lg ${
        isGovernment ? 'bg-orange-600' : 'bg-blue-600'
      }`}>
        {companyName.charAt(0)}
      </div>
    );
  };
  
  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300 border border-gray-200 overflow-hidden">
      {/* Company Header */}
      <div className="p-4 bg-gradient-to-r from-blue-600 to-blue-700">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {/* Company Logo */}
            <div className="w-12 h-12 rounded-lg flex items-center justify-center overflow-hidden bg-white">
              {getCompanyLogo()}
            </div>
            <div>
              <h3 className="text-white font-semibold text-sm">
                {companyName}
              </h3>
              <p className="text-white text-xs opacity-90">
                {company.industry || company.sector}
              </p>
            </div>
          </div>
          {isGoogle && (
            <div className="bg-white bg-opacity-20 rounded-full px-3 py-1">
              <span className="text-white text-xs font-medium">
                Featured
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Company Details */}
      <div className="p-4">
        <div className="space-y-3">
          {/* Sector */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              {company.sector}
            </span>
          </div>

          {/* Location */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              {company.location || 'Multiple Locations'}
            </span>
          </div>

          {/* Skills Required */}
          <div className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
            <span className="text-sm text-gray-600">
              {company.internship_requirements ? company.internship_requirements.slice(0, 2).join(', ') : 'Various Skills'}
              {company.internship_requirements && company.internship_requirements.length > 2 && ' +more'}
            </span>
          </div>

          {/* Company Description */}
          {company.description && (
            <div className="mt-3">
              <p className="text-xs text-gray-500 leading-relaxed" style={{
                display: '-webkit-box',
                WebkitLineClamp: 2,
                WebkitBoxOrient: 'vertical',
                overflow: 'hidden'
              }}>
                {company.description}
              </p>
            </div>
          )}
        </div>

        {/* Apply Button */}
        <div className="mt-6">
          <button
            onClick={onApply}
            className="w-full py-2 px-4 rounded-lg font-medium transition-colors bg-blue-600 text-white hover:bg-blue-700"
          >
            Apply for Internship
          </button>
        </div>

        {/* Additional Info */}
        <div className="mt-4 pt-4 border-t border-gray-100">
          <div className="flex justify-between text-xs text-gray-500">
            <span>Founded: {company.founded || 'N/A'}</span>
            <span>Employees: {company.employees || 'N/A'}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default CompanyCard;