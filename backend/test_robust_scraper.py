#!/usr/bin/env python3
"""
Test script for the robust selenium scraper
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_robust_scraper():
    """Test the robust scraper directly"""
    print("🧪 Testing Robust Selenium Scraper")
    print("=" * 50)
    
    try:
        from robust_selenium_scraper import RobustGovernmentScraper
        
        print("📋 Initializing RobustGovernmentScraper...")
        scraper = RobustGovernmentScraper()
        
        # Check if driver was initialized
        if scraper.driver is None:
            print("❌ WebDriver not initialized - check ChromeDriver installation")
            return
        
        print("✅ WebDriver initialized successfully")
        print(f"🌐 Sites configured: {len(scraper.sites)}")
        for site in scraper.sites:
            print(f"   - {site['name']}: {site['url']}")
        
        # Test with a simple skill
        test_skills = ["Python"]
        print(f"\n🎯 Testing search for: {test_skills}")
        
        # Run the scraper
        results = scraper.run(test_skills)
        
        print(f"\n📊 Results: {len(results)} courses found")
        for result in results:
            print(f"   - {result['skill']}: {result['course_url']} ({result['site']})")
        
        print("\n✅ Robust scraper test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_selenium_recommender_integration():
    """Test the selenium recommender with robust scraper"""
    print("\n🧪 Testing Selenium Recommender Integration")
    print("=" * 50)
    
    try:
        from selenium_recommender import SeleniumRecommender
        
        print("📋 Initializing SeleniumRecommender...")
        recommender = SeleniumRecommender()
        
        # Test missing skills detection
        candidate_skills = ["Python", "SQL"]
        company_requirements = ["Python", "Machine Learning", "Deep Learning"]
        
        print(f"👤 Candidate skills: {candidate_skills}")
        print(f"🏢 Company requirements: {company_requirements}")
        
        missing_skills = recommender.find_missing_skills(candidate_skills, company_requirements)
        print(f"❌ Missing skills: {missing_skills}")
        
        if missing_skills:
            print(f"\n🔍 Testing robust course scraping for missing skills...")
            skill_courses = recommender.find_courses_for_missing_skills(missing_skills)
            
            for skill, courses in skill_courses.items():
                print(f"   {skill}: {len(courses)} courses found")
                for course in courses[:1]:  # Show first course
                    print(f"      - {course['title']} ({course['provider']})")
                    print(f"        URL: {course['url']}")
        
        print("\n✅ Recommender integration test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Run all tests"""
    print("🚀 Starting Robust Selenium Scraper Tests")
    print("=" * 60)
    
    # Test 1: Direct robust scraper
    test_robust_scraper()
    
    # Test 2: Recommender integration
    test_selenium_recommender_integration()
    
    print("\n🎉 All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
