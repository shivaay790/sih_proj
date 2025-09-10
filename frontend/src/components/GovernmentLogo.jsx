import React from 'react';

const GovernmentLogo = ({ size = 'medium', showText = true }) => {
  const sizeClasses = {
    small: 'w-8 h-8',
    medium: 'w-12 h-12',
    large: 'w-16 h-16',
    xlarge: 'w-20 h-20'
  };

  return (
    <div className="flex items-center space-x-3">
      {/* Government Images side by side */}
      <div className={`${sizeClasses[size]} flex items-center space-x-1`}>
        <img 
          src="/assets/image.png" 
          alt="Government Logo 1" 
          className="h-full w-auto object-contain"
        />
        <img 
          src="/assets/image_copy.png" 
          alt="Government Logo 2" 
          className="h-full w-auto object-contain"
        />
      </div>
      
      {showText && (
        <div className="text-left">
          <div className="text-lg font-bold text-gray-800">
            Government Internship Portal
          </div>
          <div className="text-xs text-gray-600">
            Ministry of Education, Government of India
          </div>
        </div>
      )}
    </div>
  );
};

export default GovernmentLogo;
