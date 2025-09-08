#!/usr/bin/env python3
"""
Test script for the updated Selenium scraper
Tests only Swayam and NDL portals with custom ChromeDriver path
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from internship_recommender import InternshipRecommender

def test_updated_scraper():
    """Test the updated scraper with only Swayam and NDL"""
    print("🧪 Testing Updated Selenium Scraper")
    print("=" * 50)
    
    try:
        # Initialize the recommender
        print("📋 Initializing InternshipRecommender...")
        recommender = InternshipRecommender()
        
        # Check if driver was initialized
        if recommender.driver is None:
            print("❌ WebDriver not initialized - using fallback mode")
            print("🔧 Make sure ChromeDriver is installed at:")
            print("   C:\\Program Files\\chromedriver-win64\\chromedriver.exe")
            return
        
        print("✅ WebDriver initialized successfully")
        
        # Test with a simple skill
        test_skill = "Python"
        print(f"\n🎯 Testing search for: {test_skill}")
        
        # Test each portal
        for portal in recommender.portals:
            print(f"\n🔍 Testing {portal['name']}...")
            print(f"   URL: {portal['url']}")
            
            try:
                results = recommender.search_course_on_portal(portal, test_skill)
                print(f"   Results found: {len(results)}")
                
                for i, result in enumerate(results[:2], 1):  # Show first 2 results
                    print(f"   {i}. {result['title']}")
                    print(f"      Provider: {result['provider']}")
                    print(f"      Link: {result['link']}")
                    print(f"      Relevance: {result['relevance_score']}")
                    
            except Exception as e:
                print(f"   ❌ Error: {e}")
        
        # Test fallback data
        print(f"\n🔄 Testing fallback data for: {test_skill}")
        fallback = recommender.get_fallback_course_data(test_skill)
        print(f"   Title: {fallback['title']}")
        print(f"   Provider: {fallback['provider']}")
        print(f"   Duration: {fallback['duration']}")
        print(f"   Link: {fallback['link']}")
        
        print("\n✅ Test completed successfully!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Clean up
        if hasattr(recommender, 'driver') and recommender.driver:
            recommender.driver.quit()
            print("🧹 WebDriver cleaned up")

if __name__ == "__main__":
    test_updated_scraper()
