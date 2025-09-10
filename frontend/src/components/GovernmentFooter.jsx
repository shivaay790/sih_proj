import React from 'react';

const GovernmentFooter = () => {
  return (
    <footer className="bg-gray-800 text-white">
      {/* Main Footer Content */}
      <div className="container mx-auto px-4 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
          {/* Quick Links */}
          <div>
            <h3 className="text-lg font-semibold mb-4 text-blue-300">Quick Links</h3>
            <ul className="space-y-2 text-sm">
              <li><a href="/" className="hover:text-blue-300 transition-colors">Home</a></li>
              <li><a href="/companies" className="hover:text-blue-300 transition-colors">Organizations</a></li>
              <li><a href="/roadmap" className="hover:text-blue-300 transition-colors">Learning Path</a></li>
              <li><a href="/bot" className="hover:text-blue-300 transition-colors">Support</a></li>
              <li><a href="#" className="hover:text-blue-300 transition-colors">Guidelines</a></li>
            </ul>
          </div>

          {/* Government Links */}
          <div>
            <h3 className="text-lg font-semibold mb-4 text-blue-300">Government Links</h3>
            <ul className="space-y-2 text-sm">
              <li><a href="https://www.india.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">India.gov.in</a></li>
              <li><a href="https://www.education.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">Ministry of Education</a></li>
              <li><a href="https://www.mygov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">MyGov</a></li>
              <li><a href="https://www.nic.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">NIC</a></li>
              <li><a href="https://www.education.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">Ministry of Education</a></li>
            </ul>
          </div>

          {/* Educational Resources */}
          <div>
            <h3 className="text-lg font-semibold mb-4 text-blue-300">Educational Resources</h3>
            <ul className="space-y-2 text-sm">
              <li><a href="https://swayam.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">SWAYAM</a></li>
              <li><a href="https://www.ndl.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">National Digital Library</a></li>
              <li><a href="https://bharatskills.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">BharatSkills</a></li>
              <li><a href="https://www.skillindiadigital.gov.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">Skill India Digital</a></li>
              <li><a href="https://nptel.ac.in" target="_blank" rel="noopener noreferrer" className="hover:text-blue-300 transition-colors">NPTEL</a></li>
            </ul>
          </div>

          {/* Contact Information */}
          <div>
            <h3 className="text-lg font-semibold mb-4 text-blue-300">Contact Information</h3>
            <div className="space-y-2 text-sm">
              <p>Ministry of Education</p>
              <p>Government of India</p>
              <p>New Delhi - 110001</p>
              <p className="mt-2">
                <span className="text-blue-300">Email:</span> support@education.gov.in
              </p>
              <p>
                <span className="text-blue-300">Phone:</span> +91-11-23456789
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Footer */}
      <div className="border-t border-gray-700 bg-gray-900">
        <div className="container mx-auto px-4 py-4">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="text-sm text-gray-400 mb-2 md:mb-0">
              © 2024 Government of India. All rights reserved.
            </div>
            <div className="flex items-center space-x-6 text-sm">
              <a href="#" className="text-gray-400 hover:text-blue-300 transition-colors">Privacy Policy</a>
              <a href="#" className="text-gray-400 hover:text-blue-300 transition-colors">Terms of Service</a>
              <a href="#" className="text-gray-400 hover:text-blue-300 transition-colors">Accessibility</a>
              <a href="#" className="text-gray-400 hover:text-blue-300 transition-colors">Disclaimer</a>
            </div>
          </div>
          
          {/* Government Emblem */}
          <div className="flex justify-center mt-4">
            <div className="text-center text-xs text-gray-500">
              <p>This website belongs to the Government of India</p>
              <p className="mt-1">Last Updated: {new Date().toLocaleDateString('en-IN')}</p>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
};

export default GovernmentFooter;