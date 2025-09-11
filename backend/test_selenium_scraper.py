#!/usr/bin/env python3
"""
Test script for the current Selenium scraper setup
Tests the selenium_scraper.py and selenium_recommender.py integration
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_selenium_scraper():
    """Test the selenium scraper directly"""
    print("🧪 Testing Selenium Scraper Directly")
    print("=" * 50)
    
    try:
        from selenium_scraper import GovernmentCourseScraper
        
        print("📋 Initializing GovernmentCourseScraper...")
        scraper = GovernmentCourseScraper()
        
        # Check if driver was initialized
        if scraper.driver is None:
            print("❌ WebDriver not initialized - check ChromeDriver installation")
            return
        
        print("✅ WebDriver initialized successfully")
        print(f"🌐 Sites configured: {len(scraper.sites)}")
        for site in scraper.sites:
            print(f"   - {site}")
        
        # Test with a simple skill
        test_skill = "Python"
        print(f"\n🎯 Testing search for: {test_skill}")
        
        # Test each site
        for site in scraper.sites:
            print(f"\n🔍 Testing {site}...")
            try:
                result = scraper.search_site(site, test_skill)
                if result:
                    print(f"   ✅ Found: {result}")
                else:
                    print(f"   ⚠️ No results found")
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        print("\n✅ Direct scraper test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up
        if 'scraper' in locals() and scraper.driver:
            scraper.driver.quit()
            print("🧹 WebDriver cleaned up")

def test_selenium_recommender():
    """Test the selenium recommender integration"""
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
            print(f"\n🔍 Testing course scraping for missing skills...")
            skill_courses = recommender.find_courses_for_missing_skills(missing_skills)
            
            for skill, courses in skill_courses.items():
                print(f"   {skill}: {len(courses)} courses found")
                for course in courses[:1]:  # Show first course
                    print(f"      - {course['title']} ({course['provider']})")
        
        print("\n✅ Recommender integration test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_main_integration():
    """Test the main.py integration"""
    print("\n🧪 Testing Main.py Integration")
    print("=" * 50)
    
    try:
        # Test if main.py can import the selenium recommender
        import main
        print("✅ main.py imported successfully")
        
        # Check if the recommender is properly initialized
        if hasattr(main, 'internship_recommender'):
            print("✅ internship_recommender is initialized")
            print(f"   Type: {type(main.internship_recommender)}")
        else:
            print("❌ internship_recommender not found in main.py")
        
        print("\n✅ Main integration test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Run all tests"""
    print("🚀 Starting Selenium Scraper Tests")
    print("=" * 60)
    
    # Test 1: Direct scraper
    test_selenium_scraper()
    
    # Test 2: Recommender integration
    test_selenium_recommender()
    
    # Test 3: Main integration
    test_main_integration()
    
    print("\n🎉 All tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
