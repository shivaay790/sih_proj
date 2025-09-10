import React from 'react'
import { Link } from 'react-router-dom'
import GovernmentCard from '../components/GovernmentCard'
import Marquee from 'react-fast-marquee'

// Company Carousel Component
const CompanyCarousel = () => {
  const companies = [
    { name: 'Google', logo: '/assets/google.png' },
    { name: 'Microsoft', logo: '/assets/microsoft.png' },
    { name: 'Amazon', logo: '/assets/amazon.png' },
    { name: 'Apple', logo: '/assets/apple.png' },
    { name: 'Meta', logo: '/assets/meta.png' },
    { name: 'Netflix', logo: '/assets/netflix.png' },
    { name: 'Tesla', logo: '/assets/tesla.png' },
    { name: 'Airbnb', logo: '/assets/airbnb.png' },
    { name: 'Spotify', logo: '/assets/spotify.png' },
    { name: 'Twitter', logo: '/assets/twitter.png' }
  ];

  return (
    <div className="relative overflow-hidden">
      <Marquee
        speed={300}
        gradient={false}
        pauseOnHover={true}
        className="py-4"
      >
        {companies.map((company, index) => (
          <div 
            key={company.name}
            className="flex-shrink-0 flex justify-center items-center mx-12"
          >
            <img 
              src={company.logo} 
              alt={company.name} 
              className="h-20 w-auto object-contain grayscale hover:grayscale-0 transition-all duration-300"
              onError={(e) => {
                e.target.style.display = 'none';
                const fallback = e.target.nextElementSibling;
                if (fallback) fallback.style.display = 'flex';
              }}
            />
            <div 
              className="h-20 w-20 bg-gray-200 rounded-lg flex items-center justify-center text-gray-500 font-semibold text-lg"
              style={{ display: 'none' }}
            >
              {company.name.charAt(0)}
            </div>
          </div>
        ))}
      </Marquee>
    </div>
  );
};

const Home = () => {
  return (
    <div className="bg-white">
      {/* Hero Section */}
      <div 
        className="text-white relative"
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
        <div className="container mx-auto px-4 py-16">
          <div className="text-center">
            <h1 className="text-4xl md:text-5xl font-bold mb-6">
              Government Internship Portal
            </h1>
            <h2 className="text-xl md:text-2xl font-semibold mb-6">
              Ministry of Education, Government of India
            </h2>
            <p className="text-lg md:text-xl text-blue-100 mb-8 max-w-4xl mx-auto leading-relaxed">
              A comprehensive platform connecting students with government departments and ministries 
              for internship opportunities through AI-powered skill matching and personalized learning roadmaps.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                to="/companies"
                className="bg-white text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-50 transition-colors shadow-lg"
              >
                Explore Government Departments
              </Link>
              <Link
                to="/bot"
                className="border-2 border-white text-white px-8 py-3 rounded-lg font-semibold hover:bg-white hover:text-blue-600 transition-colors"
              >
                Citizen Support
              </Link>
            </div>
          </div>
        </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="container mx-auto px-4 py-12">

        {/* How It Works Section */}
        <div className="mb-16">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              How It Works
            </h2>
            <p className="text-lg text-gray-600 max-w-3xl mx-auto">
              Our system follows a structured approach to match students with government internship opportunities
            </p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <GovernmentCard
              icon="/assets/browse_icon.png"
              title="Browse Government Departments"
              description="Explore internship opportunities in various government departments and ministries across India."
              variant="primary"
            />
            <GovernmentCard
              icon="/assets/apply_assessment_icon.png"
              title="Apply & Assessment"
              description="Upload your resume, take skill assessments, and let our AI analyze your capabilities for government roles."
              variant="success"
            />
            <GovernmentCard
              icon="/assets/roadmap_icon.png"
              title="Get Learning Roadmap"
              description="Receive personalized learning paths with government-approved courses and training programs."
              variant="warning"
            />
          </div>
        </div>

        {/* Eligibility Criteria Section */}
        <div className="mb-16">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              Eligibility Criteria
            </h2>
            <p className="text-lg text-gray-600 max-w-3xl mx-auto">
              Requirements to participate in government internship programs
            </p>
          </div>
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            <GovernmentCard
              icon="/assets/age_requirement_icon.png"
              title="Age Requirement"
              description="Must be between 18-30 years of age"
            />
            <GovernmentCard
              icon="/assets/apply_assessment_icon.png"
              title="Education"
              description="Graduate or pursuing graduation from recognized university"
            />
            <GovernmentCard
              icon="/assets/indian_flag_icon.png"
              title="Citizenship"
              description="Must be an Indian citizen or OCI cardholder"
            />
            <GovernmentCard
              icon="/assets/apply_assessment_icon.png"
              title="Employment Status"
              description="Not currently employed in government or private sector"
            />
          </div>
        </div>

        {/* Associated Companies Section */}
        <div className="mb-16">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              Our Partner Organizations
            </h2>
            <p className="text-lg text-gray-600 max-w-3xl mx-auto">
              Leading technology companies and government departments
            </p>
          </div>
          <div className="bg-white rounded-lg shadow-sm p-8">
            <CompanyCarousel />
          </div>
        </div>

        {/* Statistics Section */}
        <div className="bg-gray-50 rounded-lg shadow-sm p-8 mb-16">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-800 mb-4">
              System Statistics
            </h2>
            <p className="text-lg text-gray-600">
              Our platform serves thousands of citizens across India
            </p>
          </div>
          <div className="grid md:grid-cols-4 gap-8 text-center">
            <div className="bg-white p-6 rounded-lg shadow-sm">
              <div className="text-4xl font-bold text-blue-600 mb-2">50+</div>
              <div className="text-gray-600 font-medium">Government Departments</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm">
              <div className="text-4xl font-bold text-green-600 mb-2">1000+</div>
              <div className="text-gray-600 font-medium">Available Internships</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm">
              <div className="text-4xl font-bold text-yellow-600 mb-2">500+</div>
              <div className="text-gray-600 font-medium">Government Courses</div>
            </div>
            <div className="bg-white p-6 rounded-lg shadow-sm">
              <div className="text-4xl font-bold text-purple-600 mb-2">10K+</div>
              <div className="text-gray-600 font-medium">Citizens Served</div>
            </div>
          </div>
        </div>

        {/* Call to Action */}
        <div className="text-center">
          <div className="bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg p-8 border border-blue-200">
            <h2 className="text-2xl font-bold text-gray-800 mb-4">
              Ready to Start Your Journey?
            </h2>
            <p className="text-gray-600 mb-6 max-w-2xl mx-auto">
              Join thousands of citizens who have found their perfect government internship opportunity
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Link
                to="/companies"
                className="bg-blue-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-blue-700 transition-colors shadow-lg"
              >
                Explore Departments
              </Link>
              <Link
                to="/bot"
                className="border-2 border-blue-600 text-blue-600 px-8 py-3 rounded-lg font-semibold hover:bg-blue-600 hover:text-white transition-colors"
              >
                Citizen Support
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home
