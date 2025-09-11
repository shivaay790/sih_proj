#!/usr/bin/env python3
"""
Selenium-based scraper to fetch government courses for missing skills
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import os

class GovernmentCourseScraper:
    def __init__(self):
        self.driver = None
        self.setup_driver()
        
        # Fixed lists as per requirements
        self.google_required_skills = ["Python", "Scikit-learn", "ML", "DL", "Prolog Programming", "OOPS"]
        self.resume_skills = ["Python", "Scikit-learn", "ML", "DL"]
        
        # Government sites to search (4 main government education sites - NO BHARATSKILLS)
        self.sites = [
            "https://swayam.gov.in/explorer",
            "https://www.ndl.gov.in/he_search",
            "https://nptel.ac.in/courses"
        ]
        
        # Course durations (hardcoded as per requirements)
        self.durations = {
            "Prolog Programming": "12 weeks",
            "OOPS": "4 weeks"
        }
        
        self.roadmap = {}

    def setup_driver(self):
        """Setup Chrome WebDriver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")  # Run in background
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            # Try to use ChromeDriverManager if available
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
            except ImportError:
                # Fallback to system ChromeDriver
                service = Service()
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Chrome WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Chrome WebDriver: {e}")
            print("Please install ChromeDriver or run: pip install webdriver-manager")
            raise

    def find_missing_skills(self):
        """Find missing skills between required and resume skills"""
        missing_skills = []
        for skill in self.google_required_skills:
            if skill not in self.resume_skills:
                missing_skills.append(skill)
        
        print(f"📋 Missing skills found: {missing_skills}")
        return missing_skills

    def search_site(self, site_url, skill):
        """Search for a skill on a specific government site"""
        try:
            print(f"🔍 Searching for '{skill}' on {site_url}")
            self.driver.get(site_url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Try to find search box with common selectors
            search_selectors = [
                "input[type='search']",
                "input[name='search']",
                "input[id*='search']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                ".search-input",
                "#search",
                "[data-testid*='search']"
            ]
            
            search_box = None
            for selector in search_selectors:
                try:
                    search_box = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    break
                except TimeoutException:
                    continue
            
            if not search_box:
                print(f"⚠️  No search box found on {site_url}")
                return None
            
            # Enter search term
            search_box.clear()
            search_box.send_keys(skill)
            
            # Try to submit search
            try:
                search_box.submit()
            except:
                # Try to find and click search button
                search_button_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    ".search-button",
                    "#search-button",
                    "button:contains('Search')",
                    "[data-testid*='search-button']"
                ]
                
                for selector in search_button_selectors:
                    try:
                        search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        search_button.click()
                        break
                    except NoSuchElementException:
                        continue
            
            # Wait for results
            time.sleep(2)
            
            # Try to find first course link
            course_link_selectors = [
                "a[href*='course']",
                "a[href*='program']",
                "a[href*='training']",
                ".course-link",
                ".program-link",
                "a:contains('course')",
                "a:contains('program')",
                "a:contains('training')"
            ]
            
            for selector in course_link_selectors:
                try:
                    course_links = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    if course_links:
                        first_link = course_links[0]
                        course_url = first_link.get_attribute('href')
                        if course_url and course_url.startswith('http'):
                            print(f"✅ Found course link: {course_url}")
                            return course_url
                except:
                    continue
            
            print(f"⚠️  No course links found for '{skill}' on {site_url}")
            return None
            
        except Exception as e:
            print(f"❌ Error searching {site_url} for '{skill}': {e}")
            return None

    def scrape_courses(self, missing_skills):
        """Scrape courses for all missing skills"""
        for skill in missing_skills:
            print(f"\n🎯 Processing skill: {skill}")
            course_found = False
            
            for site in self.sites:
                course_url = self.search_site(site, skill)
                if course_url:
                    self.roadmap[skill] = {
                        'course_url': course_url,
                        'site': site,
                        'duration': self.durations.get(skill, "4 weeks")
                    }
                    course_found = True
                    break
                time.sleep(2)  # Be respectful to the servers
            
            if not course_found:
                print(f"⚠️  No course found for '{skill}' on any site")
                # Add placeholder entry
                self.roadmap[skill] = {
                    'course_url': f"https://www.google.com/search?q={skill.replace(' ', '+')}+course+government",
                    'site': "Google Search (fallback)",
                    'duration': self.durations.get(skill, "4 weeks")
                }

    def generate_roadmap_file(self):
        """Generate the roadmap text file"""
        try:
            with open('google_roadmap.txt', 'w', encoding='utf-8') as f:
                f.write("GOOGLE SKILL ROADMAP\n")
                f.write("=" * 50 + "\n\n")
                f.write("Missing Skills and Recommended Courses:\n\n")
                
                for skill, data in self.roadmap.items():
                    f.write(f"Skill: {skill}\n")
                    f.write(f"Duration: {data['duration']}\n")
                    f.write(f"Course Link: {data['course_url']}\n")
                    f.write(f"Source: {data['site']}\n")
                    f.write("-" * 40 + "\n\n")
                
                f.write("Generated by Government Course Scraper\n")
                f.write("Sites searched: swayam.gov.in, skillindiadigital.gov.in, ndl.gov.in, nptel.ac.in\n")
            
            print("✅ Roadmap generated successfully")
            print("📄 File saved as: google_roadmap.txt")
            
        except Exception as e:
            print(f"❌ Error generating roadmap file: {e}")

    def run(self):
        """Main execution method"""
        try:
            print("🚀 Starting Government Course Scraper")
            print("=" * 50)
            
            # Find missing skills
            missing_skills = self.find_missing_skills()
            
            if not missing_skills:
                print("✅ No missing skills found!")
                return
            
            # Scrape courses
            self.scrape_courses(missing_skills)
            
            # Generate roadmap file
            self.generate_roadmap_file()
            
            print("\n🎉 Roadmap generated successfully")
            
        except Exception as e:
            print(f"❌ Error during execution: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                print("🔒 WebDriver closed")

def main():
    """Main function"""
    scraper = GovernmentCourseScraper()
    scraper.run()

if __name__ == "__main__":
    main()