#!/usr/bin/env python3
"""
Robust Selenium-based scraper for government education sites
Handles dynamic content, anti-scraping measures, and various site structures
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
import time
import random
import requests
from urllib.parse import urljoin, urlparse

class RobustGovernmentScraper:
    def __init__(self):
        self.driver = None
        self.setup_driver()
        
        # Government sites to search (3 main sites - NO BHARATSKILLS)
        self.sites = [
            {
                "name": "SWAYAM",
                "url": "https://swayam.gov.in/explorer",
                "search_strategy": "swayam"
            },
            {
                "name": "National Digital Library", 
                "url": "https://www.ndl.gov.in/he_search",
                "search_strategy": "ndl"
            },
            {
                "name": "NPTEL",
                "url": "https://nptel.ac.in/courses",
                "search_strategy": "nptel"
            }
        ]
        
        # Course durations
        self.durations = {
            "Prolog Programming": "12 weeks",
            "OOPS": "4 weeks",
            "Python": "8 weeks",
            "Machine Learning": "10 weeks",
            "Deep Learning": "12 weeks",
            "Scikit-learn": "6 weeks"
        }

    def setup_driver(self):
        """Setup Chrome WebDriver with anti-detection measures"""
        chrome_options = Options()
        
        # Anti-detection measures
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Random user agent
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        try:
            # Try to use ChromeDriverManager if available
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
            except ImportError:
                # Fallback to system ChromeDriver
                service = Service()
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Chrome WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Chrome WebDriver: {e}")
            print("Please install ChromeDriver or run: pip install webdriver-manager")
            raise

    def random_delay(self, min_seconds=1, max_seconds=3):
        """Add random delay to mimic human behavior"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)

    def search_swayam(self, skill):
        """Search SWAYAM specifically"""
        try:
            print(f"🔍 Searching SWAYAM for '{skill}'")
            self.driver.get("https://swayam.gov.in/explorer")
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            self.random_delay(2, 4)
            
            # Try multiple search strategies for SWAYAM
            search_selectors = [
                "input[type='text']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                "input[name*='search']",
                "input[id*='search']",
                ".search-input",
                "#search",
                "input"
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_box = element
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                print("⚠️ No search box found on SWAYAM")
                return None
            
            # Enter search term
            search_box.clear()
            search_box.send_keys(skill)
            self.random_delay(1, 2)
            
            # Try to submit
            try:
                search_box.submit()
            except:
                # Look for submit button
                submit_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    "button",
                    ".search-button",
                    "#search-button"
                ]
                
                for selector in submit_selectors:
                    try:
                        buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for button in buttons:
                            if button.is_displayed() and button.is_enabled():
                                button.click()
                                break
                        break
                    except:
                        continue
            
            # Wait for results
            self.random_delay(3, 5)
            
            # Look for course links
            course_selectors = [
                "a[href*='course']",
                "a[href*='program']",
                "a[href*='learn']",
                ".course-link",
                ".program-link",
                "a"
            ]
            
            for selector in course_selectors:
                try:
                    links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in links:
                        href = link.get_attribute('href')
                        if href and href.startswith('http') and not href.endswith('#'):
                            print(f"✅ Found SWAYAM course: {href}")
                            return href
                except:
                    continue
            
            print("⚠️ No course links found on SWAYAM")
            return None
            
        except Exception as e:
            print(f"❌ Error searching SWAYAM: {e}")
            return None

    def search_ndl(self, skill):
        """Search NDL specifically"""
        try:
            print(f"🔍 Searching NDL for '{skill}'")
            self.driver.get("https://www.ndl.gov.in/he_search")
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            self.random_delay(2, 4)
            
            # NDL specific search selectors
            search_selectors = [
                "input[type='text']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                "input[name*='search']",
                "input[id*='search']",
                ".search-input",
                "#search",
                "input"
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_box = element
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                print("⚠️ No search box found on NDL")
                return None
            
            # Enter search term
            search_box.clear()
            search_box.send_keys(skill)
            self.random_delay(1, 2)
            
            # Try to submit
            try:
                search_box.submit()
            except:
                # Look for submit button
                submit_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    "button",
                    ".search-button",
                    "#search-button"
                ]
                
                for selector in submit_selectors:
                    try:
                        buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for button in buttons:
                            if button.is_displayed() and button.is_enabled():
                                button.click()
                                break
                        break
                    except:
                        continue
            
            # Wait for results
            self.random_delay(3, 5)
            
            # Look for course links
            course_selectors = [
                "a[href*='course']",
                "a[href*='program']",
                "a[href*='learn']",
                "a[href*='study']",
                ".course-link",
                ".program-link",
                "a"
            ]
            
            for selector in course_selectors:
                try:
                    links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in links:
                        href = link.get_attribute('href')
                        if href and href.startswith('http') and not href.endswith('#'):
                            print(f"✅ Found NDL course: {href}")
                            return href
                except:
                    continue
            
            print("⚠️ No course links found on NDL")
            return None
            
        except Exception as e:
            print(f"❌ Error searching NDL: {e}")
            return None

    def search_nptel(self, skill):
        """Search NPTEL specifically"""
        try:
            print(f"🔍 Searching NPTEL for '{skill}'")
            self.driver.get("https://nptel.ac.in/courses")
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            self.random_delay(2, 4)
            
            # NPTEL specific search selectors
            search_selectors = [
                "input[type='text']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                "input[name*='search']",
                "input[id*='search']",
                ".search-input",
                "#search",
                "input"
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        if element.is_displayed() and element.is_enabled():
                            search_box = element
                            break
                    if search_box:
                        break
                except:
                    continue
            
            if not search_box:
                print("⚠️ No search box found on NPTEL")
                return None
            
            # Enter search term
            search_box.clear()
            search_box.send_keys(skill)
            self.random_delay(1, 2)
            
            # Try to submit
            try:
                search_box.submit()
            except:
                # Look for submit button
                submit_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    "button",
                    ".search-button",
                    "#search-button"
                ]
                
                for selector in submit_selectors:
                    try:
                        buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        for button in buttons:
                            if button.is_displayed() and button.is_enabled():
                                button.click()
                                break
                        break
                    except:
                        continue
            
            # Wait for results
            self.random_delay(3, 5)
            
            # Look for course links
            course_selectors = [
                "a[href*='course']",
                "a[href*='program']",
                "a[href*='learn']",
                "a[href*='study']",
                ".course-link",
                ".program-link",
                "a"
            ]
            
            for selector in course_selectors:
                try:
                    links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for link in links:
                        href = link.get_attribute('href')
                        if href and href.startswith('http') and not href.endswith('#'):
                            print(f"✅ Found NPTEL course: {href}")
                            return href
                except:
                    continue
            
            print("⚠️ No course links found on NPTEL")
            return None
            
        except Exception as e:
            print(f"❌ Error searching NPTEL: {e}")
            return None

    def search_skill(self, skill):
        """Search for a skill across all sites"""
        print(f"\n🎯 Searching for skill: {skill}")
        print("=" * 50)
        
        for site in self.sites:
            print(f"\n🌐 Searching {site['name']}...")
            
            try:
                if site['search_strategy'] == 'swayam':
                    result = self.search_swayam(skill)
                elif site['search_strategy'] == 'ndl':
                    result = self.search_ndl(skill)
                elif site['search_strategy'] == 'nptel':
                    result = self.search_nptel(skill)
                else:
                    result = None
                
                if result:
                    return {
                        'skill': skill,
                        'course_url': result,
                        'site': site['name'],
                        'duration': self.durations.get(skill, "8 weeks")
                    }
                
                # Add delay between sites
                self.random_delay(2, 4)
                
            except Exception as e:
                print(f"❌ Error with {site['name']}: {e}")
                continue
        
        # Fallback if no results found
        print(f"⚠️ No courses found for '{skill}' on any site")
        return {
            'skill': skill,
            'course_url': f"https://www.google.com/search?q={skill.replace(' ', '+')}+course+government",
            'site': "Google Search (fallback)",
            'duration': self.durations.get(skill, "8 weeks")
        }

    def scrape_courses(self, skills):
        """Scrape courses for multiple skills"""
        results = []
        
        for skill in skills:
            result = self.search_skill(skill)
            results.append(result)
            
            # Add delay between skills
            self.random_delay(3, 6)
        
        return results

    def run(self, skills=None):
        """Main execution method"""
        try:
            print("🚀 Starting Robust Government Course Scraper")
            print("=" * 60)
            
            if skills is None:
                skills = ["Python", "Machine Learning", "Deep Learning"]
            
            print(f"📋 Skills to search: {skills}")
            
            # Scrape courses
            results = self.scrape_courses(skills)
            
            # Display results
            print("\n📊 SCRAPING RESULTS:")
            print("=" * 60)
            for result in results:
                print(f"Skill: {result['skill']}")
                print(f"Site: {result['site']}")
                print(f"Duration: {result['duration']}")
                print(f"URL: {result['course_url']}")
                print("-" * 40)
            
            print(f"\n✅ Scraping completed! Found {len(results)} results")
            return results
            
        except Exception as e:
            print(f"❌ Error during execution: {e}")
            return []
        finally:
            if self.driver:
                self.driver.quit()
                print("🔒 WebDriver closed")

def main():
    """Test the robust scraper"""
    scraper = RobustGovernmentScraper()
    
    # Test with some skills
    test_skills = ["Python", "Machine Learning"]
    results = scraper.run(test_skills)
    
    print(f"\n🎉 Test completed with {len(results)} results")

if __name__ == "__main__":
    main()
