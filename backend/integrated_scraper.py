#!/usr/bin/env python3
"""
Integrated Selenium Scraper combining component design methods
Uses advanced selectors, relevance scoring, and structured data generation
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

class IntegratedGovernmentScraper:
    def __init__(self):
        self.driver = None
        self.setup_driver()
        
        # Government portals with advanced selectors (NO BHARATSKILLS)
        self.portals = [
            {
                "name": "SWAYAM",
                "url": "https://swayam.gov.in/explorer",
                "search_selector": "div.mat-mdc-form-field-infix input, .mat-mdc-form-field-infix input, input[type='search'], input[name='search'], input[placeholder*='search']",
                "result_selector": ".col-xl-4.col-lg-6.col-md-6.col-12, .course-card, .card, .course-item",
                "title_selector": "h3, h4, .title, .course-title, .card-title",
                "link_selector": "a"
            },
            {
                "name": "National Digital Library",
                "url": "https://www.ndl.gov.in/he_search",
                "search_selector": "input.form-control.dropdown-toggle.input-search, .form-control.dropdown-toggle.input-search, input[type='search'], input[name='search']",
                "result_selector": "a",
                "title_selector": "h3, h4, .title, .course-title",
                "link_selector": "a"
            },
            {
                "name": "NPTEL",
                "url": "https://nptel.ac.in/courses",
                "search_selector": "input[type='search'], input[name='search'], input[placeholder*='search'], .search-input",
                "result_selector": ".course-card, .card, .course-item, .result-item",
                "title_selector": "h3, h4, .title, .course-title, .card-title",
                "link_selector": "a"
            }
        ]

    def setup_driver(self):
        """Setup Chrome WebDriver with options"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        try:
            # Try ChromeDriverManager first, then fallback to system path
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
                print("✅ Using ChromeDriverManager")
            except ImportError:
                # Try system ChromeDriver path
                chromedriver_path = r"C:\Program Files\chromedriver-win64\chromedriver.exe"
                if os.path.exists(chromedriver_path):
                    service = Service(chromedriver_path)
                    print("✅ Using system ChromeDriver")
                else:
                    service = Service()
                    print("✅ Using default ChromeDriver")
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Chrome WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Chrome WebDriver: {e}")
            print("Using fallback mode without web scraping")
            self.driver = None

    def search_course_on_portal(self, portal: Dict[str, Any], skill: str) -> List[Dict[str, Any]]:
        """Search for courses on a specific government portal with advanced selectors"""
        if not self.driver:
            return []
        
        try:
            print(f"🔍 Searching for '{skill}' on {portal['name']}")
            self.driver.get(portal['url'])
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Find search input using advanced selectors
            search_box = None
            selectors_to_try = [
                portal['search_selector'],
                "div.mat-mdc-form-field-infix input",
                ".mat-mdc-form-field-infix input",
                "input.form-control.dropdown-toggle.input-search",
                ".form-control.dropdown-toggle.input-search",
                "input[type='search']",
                "input[name='search']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                "#search",
                ".search-input"
            ]
            
            for selector in selectors_to_try:
                try:
                    search_box = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    print(f"✅ Found search box using selector: {selector}")
                    break
                except TimeoutException:
                    continue
            
            if not search_box:
                print(f"⚠️ No search box found on {portal['name']}")
                return []
            
            # Clear and enter search term
            print(f"📝 Entering search term: '{skill}'")
            search_box.clear()
            search_box.send_keys(skill)
            
            # Submit search with multiple methods
            search_submitted = False
            
            # First try pressing Enter (most reliable)
            try:
                print("🔄 Attempting to submit search via Enter key...")
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                search_submitted = True
                print("✅ Search submitted via Enter key")
            except Exception as e:
                print(f"⚠️ Enter key failed: {e}")
            
            if not search_submitted:
                # Try to find and click a search button
                search_button_selectors = [
                    "button[type='submit']",
                    "input[type='submit']",
                    ".search-button",
                    "#search-button",
                    "button:contains('Search')",
                    "input[value*='Search']",
                    "button[class*='search']",
                    "input[class*='search']"
                ]
                
                for selector in search_button_selectors:
                    try:
                        search_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                        search_button.click()
                        search_submitted = True
                        print(f"✅ Search submitted via button: {selector}")
                        break
                    except:
                        continue
            
            if not search_submitted:
                # Last resort: try .submit()
                try:
                    print("🔄 Attempting to submit search via .submit()...")
                    search_box.submit()
                    search_submitted = True
                    print("✅ Search submitted via .submit()")
                except Exception as e:
                    print(f"⚠️ .submit() failed: {e}")
            
            # Wait for search results to load
            print("⏳ Waiting for search results to load...")
            time.sleep(5)
            
            # Handle different portals based on their specific logic
            if portal['name'] == 'National Digital Library':
                return self._extract_ndli_results(skill, portal)
            else:
                return self._extract_card_results(skill, portal)
                
        except Exception as e:
            print(f"❌ Error searching {portal['name']} for '{skill}': {e}")
            return []

    def _extract_ndli_results(self, skill: str, portal: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract results from NDL portal with advanced filtering"""
        try:
            print(f"🔍 Extracting NDL results for '{skill}'")
            
            # Find all anchor tags
            all_anchors = self.driver.find_elements(By.CSS_SELECTOR, "a")
            print(f"📋 Found {len(all_anchors)} anchor tags on NDL")
            
            # Filter out navigation and system links
            content_anchors = []
            navigation_keywords = ['browse', 'login', 'register', 'about', 'contact', 'help', 'home', 'search', 'menu', 'nav']
            
            for anchor in all_anchors:
                try:
                    anchor_text = anchor.text.strip()
                    anchor_href = anchor.get_attribute('href') or ""
                    
                    # Skip navigation links
                    if (not anchor_text or 
                        any(keyword in anchor_text.lower() for keyword in navigation_keywords) or
                        anchor_href.endswith('#') or
                        'ndl.gov.in' in anchor_href and len(anchor_text) < 3):
                        continue
                    
                    # Look for content-related links
                    if (len(anchor_text) > 5 and 
                        anchor_href and 
                        anchor_href.startswith('http') and
                        not anchor_href.endswith('#')):
                        content_anchors.append(anchor)
                        
                except:
                    continue
            
            print(f"📋 Found {len(content_anchors)} potential content anchors")
            
            # Extract up to 3 results with relevance scores
            results = []
            for i, anchor in enumerate(content_anchors[:3]):
                try:
                    course_title = anchor.text.strip()
                    course_link = anchor.get_attribute('href')
                    
                    if course_title and course_link and course_link.startswith('http'):
                        # Calculate relevance score
                        relevance_score = self.calculate_relevance_score(course_title, skill)
                        
                        result = {
                            "title": course_title,
                            "provider": portal['name'],
                            "duration": self.estimate_duration(skill),
                            "link": course_link,
                            "relevance_score": relevance_score
                        }
                        results.append(result)
                        
                        print(f"📝 NDL Result {i+1}: '{course_title}' (Score: {relevance_score})")
                        
                except Exception as e:
                    print(f"⚠️ Error processing NDL anchor {i+1}: {e}")
                    continue
            
            # Sort by relevance score (highest first)
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            print(f"✅ Extracted {len(results)} NDL results for {skill}")
            return results
                
        except Exception as e:
            print(f"❌ Error extracting NDL results: {e}")
            return []

    def _extract_card_results(self, skill: str, portal: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract results from card-based portals"""
        try:
            print(f"🔍 Extracting card results for '{skill}' from {portal['name']}")
            
            # Find all course cards
            all_cards = self.driver.find_elements(By.CSS_SELECTOR, portal['result_selector'])
            print(f"📋 Found {len(all_cards)} cards on {portal['name']}")
            
            if len(all_cards) == 0:
                print("⚠️ No cards found, trying alternative selectors...")
                # Try alternative selectors
                alternative_selectors = [
                    ".course-card",
                    ".card",
                    ".course-item",
                    "[class*='course']",
                    "[class*='card']",
                    ".result-item",
                    ".search-result",
                    "[class*='result']"
                ]
                
                for alt_selector in alternative_selectors:
                    alt_cards = self.driver.find_elements(By.CSS_SELECTOR, alt_selector)
                    if alt_cards:
                        print(f"✅ Found {len(alt_cards)} cards with selector: {alt_selector}")
                        all_cards = alt_cards
                        break
                
                if len(all_cards) == 0:
                    print("❌ No cards found with any selector")
                    return []
            
            # Extract up to 3 results with relevance scores
            results = []
            for i, card in enumerate(all_cards[:3]):
                try:
                    print(f"📝 Extracting data from card {i+1}...")
                    
                    # Extract course title from heading element or link
                    course_title = "NA"
                    course_link = "NA"
                    provider = portal['name']
                    
                    # Try to find heading element first
                    try:
                        heading = card.find_element(By.CSS_SELECTOR, "h1, h2, h3, h4, h5, h6, .title, .course-title")
                        course_title = heading.text.strip()
                        print(f"✅ Found title from heading: '{course_title}'")
                    except NoSuchElementException:
                        print("⚠️ No heading found, trying link element...")
                        # Try to find link element
                        try:
                            link = card.find_element(By.CSS_SELECTOR, "a")
                            course_title = link.text.strip()
                            course_link = link.get_attribute('href')
                            print(f"✅ Found title from link: '{course_title}'")
                            print(f"✅ Found link: '{course_link}'")
                        except NoSuchElementException:
                            print("⚠️ No link found, using card text...")
                            # Fallback to any text in the card
                            course_title = card.text.strip()[:100] if card.text.strip() else "NA"
                            print(f"📝 Using card text: '{course_title}'")
                    
                    # If we don't have a link yet, try to find one
                    if course_link == "NA":
                        print("🔍 Looking for link in card...")
                        try:
                            link = card.find_element(By.CSS_SELECTOR, "a")
                            course_link = link.get_attribute('href')
                            print(f"✅ Found link: '{course_link}'")
                        except NoSuchElementException:
                            print("⚠️ No link found in card")
                    
                    # Validate the result
                    if (course_title and course_title != "NA" and 
                        len(course_title) > 3 and 
                        not any(phrase in course_title.lower() for phrase in ["sorry", "no result", "not found", "error"]) and
                        course_link and course_link.startswith('http')):
                        
                        # Calculate relevance score
                        relevance_score = self.calculate_relevance_score(course_title, skill)
                        
                        result = {
                            "title": course_title,
                            "provider": provider,
                            "duration": self.estimate_duration(skill),
                            "link": course_link,
                            "relevance_score": relevance_score
                        }
                        results.append(result)
                        
                        print(f"✅ Valid result {i+1}: '{course_title}' (Score: {relevance_score})")
                    else:
                        print(f"⚠️ Invalid result {i+1} - title: '{course_title}', link: '{course_link}'")
                        
                except Exception as e:
                    print(f"⚠️ Error processing card {i+1}: {e}")
                    continue
            
            # Sort by relevance score (highest first)
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            print(f"✅ Extracted {len(results)} card results for {skill}")
            return results
                
        except Exception as e:
            print(f"❌ Error extracting card results: {e}")
            return []

    def calculate_relevance_score(self, course_title: str, skill: str) -> int:
        """Calculate relevance score for a course based on skill match"""
        if not course_title or not skill:
            return 0
        
        title_lower = course_title.lower()
        skill_lower = skill.lower()
        
        # Exact keyword match = +2 points
        if skill_lower in title_lower:
            return 2
        
        # Partial match or synonym = +1 point
        skill_words = skill_lower.split()
        for word in skill_words:
            if len(word) > 3 and word in title_lower:
                return 1
        
        # Check for common synonyms
        synonyms = {
            'python': ['python', 'py'],
            'machine learning': ['ml', 'machine learning', 'ml algorithms'],
            'deep learning': ['dl', 'deep learning', 'neural networks'],
            'data science': ['data science', 'data analysis', 'analytics'],
            'web development': ['web dev', 'frontend', 'backend', 'full stack'],
            'database': ['db', 'database', 'sql', 'mysql', 'postgresql'],
            'programming': ['coding', 'development', 'software'],
            'oops': ['object oriented', 'oop', 'oops'],
            'prolog': ['prolog programming', 'logic programming']
        }
        
        for skill_key, syn_list in synonyms.items():
            if skill_key in skill_lower:
                for synonym in syn_list:
                    if synonym in title_lower:
                        return 1
        
        return 0

    def estimate_duration(self, skill: str) -> str:
        """Estimate course duration based on skill complexity"""
        duration_map = {
            "Prolog Programming": "12 weeks",
            "OOPS": "4 weeks",
            "Machine Learning": "8 weeks",
            "Deep Learning": "10 weeks",
            "Data Science": "12 weeks",
            "Python": "6 weeks",
            "Java": "8 weeks",
            "React": "6 weeks",
            "AWS": "8 weeks",
            "Azure": "6 weeks"
        }
        
        return duration_map.get(skill, "6 weeks")

    def get_fallback_course_data(self, skill: str) -> Dict[str, str]:
        """Get fallback course data when web scraping fails"""
        # Hardcoded fallback data for the 3 government sites
        fallback_courses = {
            "Prolog Programming": {
                "title": "Prolog Programming Course",
                "provider": "National Digital Library",
                "duration": "12 weeks",
                "link": "https://www.ndl.gov.in/"
            },
            "OOPS": {
                "title": "Object Oriented Programming",
                "provider": "SWAYAM",
                "duration": "4 weeks",
                "link": "https://swayam.gov.in/"
            },
            "Python": {
                "title": "Python Programming",
                "provider": "SWAYAM",
                "duration": "8 weeks",
                "link": "https://swayam.gov.in/"
            },
            "Machine Learning": {
                "title": "Machine Learning Fundamentals",
                "provider": "NPTEL",
                "duration": "10 weeks",
                "link": "https://nptel.ac.in/"
            },
            "Deep Learning": {
                "title": "Deep Learning Course",
                "provider": "National Digital Library",
                "duration": "12 weeks",
                "link": "https://www.ndl.gov.in/"
            },
            "Scikit-learn": {
                "title": "Machine Learning with Scikit-learn",
                "provider": "SWAYAM",
                "duration": "8 weeks",
                "link": "https://swayam.gov.in/"
            }
        }
        
        if skill in fallback_courses:
            return fallback_courses[skill]
        
        # Generic fallback - alternate between the 3 sites
        import random
        portal = random.choice(["SWAYAM", "National Digital Library", "NPTEL"])
        if portal == "SWAYAM":
            link = "https://swayam.gov.in/"
        elif portal == "National Digital Library":
            link = "https://www.ndl.gov.in/"
        else:
            link = "https://nptel.ac.in/"
        
        return {
            "title": f"{skill} Course",
            "provider": portal,
            "duration": "8 weeks",
            "link": link
        }

    def find_courses_for_missing_skills(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Find top courses for each missing skill with relevance scoring"""
        skill_courses = {}
        
        print("\n" + "="*60)
        print("🔍 INTEGRATED COURSE SEARCH")
        print("="*60)
        print(f"📋 Missing Skills to Search: {missing_skills}")
        print(f"🌐 Active Portals: {[p['name'] for p in self.portals]}")
        print("="*60)
        
        for skill in missing_skills:
            print(f"\n🎯 SEARCHING FOR SKILL: {skill}")
            print("-" * 40)
            all_courses = []
            
            # Search all portals for this skill
            for portal in self.portals:
                print(f"\n🌐 Searching {portal['name']}...")
                print(f"   URL: {portal['url']}")
                results = self.search_course_on_portal(portal, skill)
                
                if results:
                    print(f"✅ Found {len(results)} results on {portal['name']}")
                    # Log each course found
                    for i, course in enumerate(results, 1):
                        print(f"      {i}. {course.get('title', 'N/A')}")
                        print(f"         Link: {course.get('link', 'N/A')}")
                        print(f"         Relevance: {course.get('relevance_score', 'N/A')}")
                    all_courses.extend(results)
                else:
                    print(f"⚠️ No results found on {portal['name']}")
                
                time.sleep(2)  # Be respectful to servers
            
            # If no courses found, use fallback
            if not all_courses:
                print(f"⚠️ No courses found for {skill}, using fallback data")
                fallback = self.get_fallback_course_data(skill)
                fallback_course = {
                    "title": fallback['title'],
                    "provider": fallback['provider'],
                    "duration": fallback['duration'],
                    "link": fallback['link'],
                    "relevance_score": 1  # Give fallback a low score
                }
                all_courses = [fallback_course]
                print(f"📝 Using fallback course: {fallback_course['title']}")
            
            # Sort by relevance score (highest first) and take top 2
            all_courses.sort(key=lambda x: x.get('relevance_score', 0), reverse=True)
            top_courses = all_courses[:2]  # Take top 2 courses
            
            skill_courses[skill] = top_courses
            
            print(f"\n📊 SUMMARY FOR '{skill}':")
            print(f"   Total courses found: {len(all_courses)}")
            print(f"   Top courses selected: {len(top_courses)}")
            
            # Log final selected courses
            for i, course in enumerate(top_courses, 1):
                print(f"   🎯 Selected {i}: {course.get('title', 'N/A')} (Score: {course.get('relevance_score', 'N/A')})")
        
        print("\n" + "="*60)
        print("✅ INTEGRATED COURSE SEARCH COMPLETED")
        print("="*60)
        
        return skill_courses

    def generate_structured_roadmap_with_resume(self, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for resume uploader"""
        print("=" * 60)
        print("🏗️ STARTING generate_structured_roadmap_with_resume (Integrated)")
        print("=" * 60)
        print(f"🏢 Company: {company['company_name']}")
        print(f"❌ Missing skills: {missing_skills}")
        
        recommendations = []
        
        for i, skill in enumerate(missing_skills, 1):
            print(f"🔧 Processing skill {i}/{len(missing_skills)}: {skill}")
            courses = skill_courses.get(skill, [])
            
            resources = []
            
            if courses:
                for course in courses:
                    resource = {
                        "title": course['title'],
                        "provider": course['provider'],
                        "url": course['link'],
                        "type": "course"
                    }
                    resources.append(resource)
                    print(f"   ✅ Added resource: {course['title']} ({course['provider']})")
            
            if not resources:
                fallback_resource = {
                    "title": f"Search for {skill} courses online",
                    "provider": "Various",
                    "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+course",
                    "type": "tutorial"
                }
                resources.append(fallback_resource)
                print(f"   🔄 Added fallback resource for {skill}")
            
            recommendation = {
                "id": i,
                "rank": i,
                "title": skill,
                "description": f"Learn {skill} to meet {company['company_name']} requirements",
                "duration": courses[0]['duration'] if courses else "8 weeks",
                "category": "Skill Development",
                "relevance": 0.9 - (i * 0.1),
                "resources": resources,
                "tags": ["Skill Development", skill],
                "prerequisites": []
            }
            recommendations.append(recommendation)
            print(f"   ✅ Created recommendation: {recommendation['title']}")
        
        structured_data = {
            "roadmapTitle": f"{company['company_name']} Internship Skill Development Roadmap (Integrated Scraper)",
            "generatedAt": datetime.now().isoformat() + "Z",
            "company": {
                "name": company['company_name'],
                "requirements": company['internship_requirements']
            },
            "candidate": {
                "name": "Resume Uploader",
                "skills": []
            },
            "recommendations": recommendations,
            "summary": f"Complete {len(missing_skills)} skills to meet {company['company_name']} requirements",
            "totalSteps": len(recommendations)
        }
        
        print(f"📊 Generated structured data with {len(recommendations)} recommendations")
        print("=" * 60)
        print("✅ COMPLETED generate_structured_roadmap_with_resume (Integrated)")
        print("=" * 60)
        
        return structured_data

    def __del__(self):
        """Cleanup WebDriver"""
        if self.driver:
            self.driver.quit()

def main():
    """Test the integrated scraper"""
    scraper = IntegratedGovernmentScraper()
    
    # Test with some skills
    test_skills = ["Python", "Machine Learning"]
    results = scraper.find_courses_for_missing_skills(test_skills)
    
    print(f"\n🎉 Test completed with results for {len(results)} skills")

if __name__ == "__main__":
    main()
