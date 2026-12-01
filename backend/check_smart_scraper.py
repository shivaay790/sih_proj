#!/usr/bin/env python3
"""
Test script for the smart selenium scraper
"""

import sys
import os

# Add the backend directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_smart_scraper():
    """Test the smart scraper directly"""
    print("🧪 Testing Smart Selenium Scraper")
    print("=" * 50)
    
    try:
        from smart_selenium_scraper import SmartGovernmentScraper
        
        print("📋 Initializing SmartGovernmentScraper...")
        scraper = SmartGovernmentScraper()
        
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
        
        print("\n✅ Smart scraper test completed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Run the test"""
    print("🚀 Starting Smart Selenium Scraper Test")
    print("=" * 60)
    
    test_smart_scraper()
    
    print("\n🎉 Test completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
