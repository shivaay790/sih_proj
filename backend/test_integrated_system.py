#!/usr/bin/env python3
"""
Test script for the integrated scraper and recommender system
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_integrated_scraper():
    """Test the integrated scraper directly"""
    print("🧪 Testing Integrated Scraper")
    print("=" * 50)
    
    try:
        from integrated_scraper import IntegratedGovernmentScraper
        
        print("📋 Initializing IntegratedGovernmentScraper...")
        scraper = IntegratedGovernmentScraper()
        
        # Check if driver was initialized
        if scraper.driver is None:
            print("❌ WebDriver not initialized - check ChromeDriver installation")
            return False
        
        print("✅ WebDriver initialized successfully")
        print(f"🌐 Portals configured: {len(scraper.portals)}")
        for portal in scraper.portals:
            print(f"   - {portal['name']}: {portal['url']}")
        
        # Test with a simple skill
        test_skills = ["Python"]
        print(f"\n🎯 Testing search for: {test_skills}")
        
        # Run the scraper
        results = scraper.find_courses_for_missing_skills(test_skills)
        
        print(f"\n📊 Results: {len(results)} skills processed")
        for skill, courses in results.items():
            print(f"   - {skill}: {len(courses)} courses found")
            for course in courses:
                print(f"     * {course['title']} ({course['provider']}) - Score: {course['relevance_score']}")
        
        print("\n✅ Integrated scraper test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_integrated_recommender():
    """Test the integrated recommender"""
    print("\n🧪 Testing Integrated Recommender")
    print("=" * 50)
    
    try:
        from integrated_recommender import IntegratedRecommender
        
        print("📋 Initializing IntegratedRecommender...")
        recommender = IntegratedRecommender()
        
        # Test database loading
        print("📚 Testing database loading...")
        data = recommender.load_database()
        print(f"✅ Database loaded: {len(data.get('companies', []))} companies, {len(data.get('candidates', []))} candidates")
        
        # Test missing skills detection
        print("🔍 Testing missing skills detection...")
        candidate_skills = ["Python", "Machine Learning"]
        company_requirements = ["Python", "Machine Learning", "Deep Learning", "OOPS"]
        missing_skills = recommender.find_missing_skills(candidate_skills, company_requirements)
        print(f"✅ Missing skills detected: {missing_skills}")
        
        # Test fallback courses
        print("📚 Testing fallback courses...")
        fallback_courses = recommender._get_fallback_courses(missing_skills)
        print(f"✅ Fallback courses generated for {len(fallback_courses)} skills")
        
        print("\n✅ Integrated recommender test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_full_integration():
    """Test the full integration with mock data"""
    print("\n🧪 Testing Full Integration")
    print("=" * 50)
    
    try:
        from integrated_recommender import IntegratedRecommender
        
        # Create mock resume data
        class MockResume:
            def __init__(self):
                self.skills = [
                    {"skill": "Python"},
                    {"skill": "Machine Learning"}
                ]
        
        mock_resume = MockResume()
        
        print("📋 Testing full recommendation flow...")
        recommender = IntegratedRecommender()
        
        # Test with company ID 1 (Google)
        print("🏢 Testing with Google (Company ID: 1)...")
        result = recommender.recommend_internship_with_resume(1, mock_resume)
        
        if "error" in result:
            print(f"❌ Error in recommendation: {result['error']}")
            return False
        
        print("✅ Recommendation generated successfully!")
        print(f"📋 Roadmap Title: {result.get('roadmapTitle', 'N/A')}")
        print(f"📊 Total Steps: {result.get('totalSteps', 0)}")
        print(f"📝 Summary: {result.get('summary', 'N/A')}")
        
        if result.get('recommendations'):
            print(f"🎯 Recommendations: {len(result['recommendations'])}")
            for i, rec in enumerate(result['recommendations'][:3], 1):
                print(f"   {i}. {rec['title']} - {rec['duration']}")
        
        print("\n✅ Full integration test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Integrated System Tests")
    print("=" * 60)
    
    tests = [
        ("Integrated Scraper", test_integrated_scraper),
        ("Integrated Recommender", test_integrated_recommender),
        ("Full Integration", test_full_integration)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 Running {test_name} Test...")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed! Integration is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the errors above.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()
