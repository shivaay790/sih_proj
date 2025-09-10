import React from 'react';

const GovernmentCard = ({ 
  title, 
  description, 
  icon, 
  onClick, 
  variant = 'default',
  className = '',
  children 
}) => {
  const baseClasses = "bg-white rounded-lg shadow-md border border-gray-200 hover:shadow-lg transition-all duration-300 cursor-pointer";
  
  const variantClasses = {
    default: "hover:border-blue-300",
    primary: "border-blue-200 bg-blue-50 hover:border-blue-400",
    success: "border-green-200 bg-green-50 hover:border-green-400",
    warning: "border-yellow-200 bg-yellow-50 hover:border-yellow-400",
    danger: "border-red-200 bg-red-50 hover:border-red-400"
  };

  return (
    <div 
      className={`${baseClasses} ${variantClasses[variant]} ${className}`}
      onClick={onClick}
    >
      <div className="p-6">
        {/* Header with Icon */}
        <div className="flex items-start space-x-4">
          {icon && (
            <div className="flex-shrink-0">
              <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
                {icon.startsWith('http') || icon.startsWith('/assets/') ? (
                  <img 
                    src={icon} 
                    alt={title} 
                    className="w-8 h-8 object-contain"
                    onError={(e) => {
                      e.target.style.display = 'none';
                    }}
                  />
                ) : (
                  <span className="text-2xl">{icon}</span>
                )}
              </div>
            </div>
          )}
          
          <div className="flex-1 min-w-0">
            <h3 className="text-lg font-semibold text-gray-800 mb-2">
              {title}
            </h3>
            {description && (
              <p className="text-gray-600 text-sm leading-relaxed">
                {description}
              </p>
            )}
          </div>
        </div>

        {/* Content */}
        {children && (
          <div className="mt-4">
            {children}
          </div>
        )}

        {/* Action Indicator */}
        {onClick && (
          <div className="mt-4 flex items-center text-blue-600 text-sm font-medium">
            <span>Learn More</span>
            <svg className="w-4 h-4 ml-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </div>
        )}
      </div>
    </div>
  );
};

export default GovernmentCard;
