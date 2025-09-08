#!/usr/bin/env python3
"""
Internship Recommendation Assistant
Compares candidate skills with company requirements and generates roadmaps
"""

import json
import os
from typing import List, Dict, Any, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time

class InternshipRecommender:
    def __init__(self):
        self.driver = None
        self.setup_driver()
        
        # Government portals to search (4 portals for comprehensive coverage)
        self.portals = [
            {
                "name": "BharatSkills",
                "url": "https://bharatskills.gov.in/",
                "search_selector": "div.mat-mdc-form-field-infix input",
                "result_selector": ".col-xl-4.col-lg-6.col-md-6.col-12"
            },
            {
                "name": "SkillIndiaDigital",
                "url": "https://www.skillindiadigital.gov.in/courses",
                "search_selector": "div.mat-mdc-form-field-infix input",
                "result_selector": ".col-xl-4.col-lg-6.col-md-6.col-12"
            },
            {
                "name": "Swayam",
                "url": "https://swayam.gov.in/explorer",
                "search_selector": "div.mat-mdc-form-field-infix input",
                "result_selector": ".col-xl-4.col-lg-6.col-md-6.col-12"
            },
            {
                "name": "NDL",
                "url": "https://www.ndl.gov.in/he_search",
                "search_selector": "input.form-control.dropdown-toggle.input-search",
                "result_selector": "a"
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
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
            except ImportError:
                service = Service()
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            print("✅ Chrome WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Chrome WebDriver: {e}")
            print("Using fallback mode without web scraping")
            self.driver = None

    def load_database(self) -> Dict[str, Any]:
        """Load the synthetic database from individual JSON files"""
        try:
            # Get the absolute path to the database directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            database_dir = os.path.join(project_root, "database")
            
            # Load companies
            companies_path = os.path.join(database_dir, "companies.json")
            with open(companies_path, 'r', encoding='utf-8') as f:
                companies = json.load(f)
            
            # Load candidates
            candidates_path = os.path.join(database_dir, "candidates.json")
            with open(candidates_path, 'r', encoding='utf-8') as f:
                candidates = json.load(f)
            
            # Load internships (if exists, otherwise create from companies)
            internships_path = os.path.join(database_dir, "internships.json")
            try:
                with open(internships_path, 'r', encoding='utf-8') as f:
                    internships = json.load(f)
            except FileNotFoundError:
                # Create internships from companies if file doesn't exist
                internships = []
                for company in companies:
                    internships.append({
                        "id": company["id"],
                        "title": f"{company['company_name']} Intern",
                        "company": company["company_name"],
                        "location": company["location"],
                        "duration": "12 weeks",
                        "skills_required": company["internship_requirements"],
                        "description": f"Internship opportunity at {company['company_name']} in {company['location']}",
                        "capacity": 5
                    })
            
            return {
                "companies": companies,
                "candidates": candidates,
                "internships": internships
            }
        except FileNotFoundError as e:
            print(f"❌ Database file not found: {e}")
            return {"companies": [], "candidates": [], "internships": []}

    def find_missing_skills(self, candidate_skills: List[str], company_requirements: List[str]) -> List[str]:
        """Find skills that candidate lacks but company requires"""
        candidate_skills_lower = [skill.lower().strip() for skill in candidate_skills]
        missing_skills = []
        
        for requirement in company_requirements:
            requirement_lower = requirement.lower().strip()
            if requirement_lower not in candidate_skills_lower:
                missing_skills.append(requirement)
        
        return missing_skills

    def search_course_on_portal(self, portal: Dict[str, Any], skill: str) -> List[Dict[str, str]]:
        """Search for courses on a specific government portal and return up to 3 results with relevance scores"""
        if not self.driver:
            return []
        
        try:
            print(f"🔍 Searching for '{skill}' on {portal['name']}")
            self.driver.get(portal['url'])
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Find search input using specific selector with fallbacks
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
                print(f"⚠️  No search box found on {portal['name']} with any selector")
                # Debug: Print all input elements found on the page
                try:
                    all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                    print(f"🔍 Found {len(all_inputs)} input elements on {portal['name']}")
                    for i, inp in enumerate(all_inputs[:5]):  # Show first 5 inputs
                        try:
                            inp_type = inp.get_attribute('type') or 'no-type'
                            inp_class = inp.get_attribute('class') or 'no-class'
                            inp_placeholder = inp.get_attribute('placeholder') or 'no-placeholder'
                            print(f"   Input {i+1}: type='{inp_type}', class='{inp_class}', placeholder='{inp_placeholder}'")
                        except:
                            print(f"   Input {i+1}: Could not get attributes")
                except Exception as e:
                    print(f"   Debug error: {e}")
                return {"title": "NA", "provider": "NA", "duration": "NA", "link": "NA"}
            
            # Clear and enter search term
            print(f"📝 Entering search term: '{skill}'")
            search_box.clear()
            search_box.send_keys(skill)
            
            # Submit search with multiple methods
            search_submitted = False
            
            # First try pressing Enter (most reliable for modern web apps)
            try:
                print("🔄 Attempting to submit search via Enter key...")
                from selenium.webdriver.common.keys import Keys
                search_box.send_keys(Keys.RETURN)
                search_submitted = True
                print("✅ Search submitted via Enter key")
            except Exception as e:
                print(f"⚠️  Enter key failed: {e}")
            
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
                # Last resort: try .submit() but don't rely on it
                try:
                    print("🔄 Attempting to submit search via .submit()...")
                    search_box.submit()
                    search_submitted = True
                    print("✅ Search submitted via .submit()")
                except Exception as e:
                    print(f"⚠️  .submit() failed: {e}")
            
            if not search_submitted:
                print("⚠️  Could not submit search, proceeding anyway...")
            
            # Wait for search results to load with longer timeout
            print("⏳ Waiting for search results to load...")
            time.sleep(5)  # Increased wait time
            
            # Check if URL changed (indicating search was executed)
            current_url = self.driver.current_url
            print(f"🌐 Current URL after search: {current_url}")
            
            # Check if page content changed
            try:
                page_source_length = len(self.driver.page_source)
                print(f"📄 Page source length: {page_source_length} characters")
            except:
                print("⚠️  Could not get page source length")
            
            # Handle different portals based on their specific logic
            if portal['name'] == 'NDL':
                return self._extract_ndli_results(skill, portal)
            else:
                return self._extract_card_results(skill, portal)
                
        except Exception as e:
            print(f"❌ Error searching {portal['name']} for '{skill}': {e}")
            return []
    
    def _extract_ndli_results(self, skill: str, portal: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extract up to 3 results from NDL portal with relevance scores"""
        try:
            print(f"🔍 Looking for results using selector: {portal['result_selector']}")
            
            # Find all anchor tags first to see what's available
            all_anchors = self.driver.find_elements(By.CSS_SELECTOR, "a")
            print(f"📋 Found {len(all_anchors)} anchor tags on the page")
            
            # Filter out navigation and system links, look for content links
            content_anchors = []
            navigation_keywords = ['browse', 'login', 'register', 'about', 'contact', 'help', 'home', 'search', 'menu', 'nav']
            
            for anchor in all_anchors:
                try:
                    anchor_text = anchor.text.strip()
                    anchor_href = anchor.get_attribute('href') or ""
                    
                    # Skip if it's a navigation link or has no meaningful text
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
            for i, anchor in enumerate(content_anchors[:3]):  # Limit to 3 results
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
                        
                        print(f"📝 Result {i+1}: '{course_title}' (Score: {relevance_score})")
                        
                except Exception as e:
                    print(f"⚠️  Error processing anchor {i+1}: {e}")
                    continue
            
            # Sort by relevance score (highest first)
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            print(f"✅ Extracted {len(results)} results for {skill}")
            return results
                
        except Exception as e:
            print(f"❌ Error extracting NDL results: {e}")
            return []
    
    def _extract_card_results(self, skill: str, portal: Dict[str, Any]) -> List[Dict[str, str]]:
        """Extract up to 3 results from card-based portals with relevance scores"""
        try:
            print(f"🔍 Looking for course cards using selector: {portal['result_selector']}")
            
            # Find all course cards first to see what's available
            all_cards = self.driver.find_elements(By.CSS_SELECTOR, portal['result_selector'])
            print(f"📋 Found {len(all_cards)} course cards on the page")
            
            if len(all_cards) == 0:
                print("⚠️  No course cards found, trying alternative selectors...")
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
                    print("❌ No course cards found with any selector")
                    # Check if it's a "no results" page
                    page_text = self.driver.page_source.lower()
                    if any(phrase in page_text for phrase in ["no result", "no search result", "not found", "sorry"]):
                        print("📄 Page indicates no search results found")
                    return []
            
            # Extract up to 3 results with relevance scores
            results = []
            for i, card in enumerate(all_cards[:3]):  # Limit to 3 results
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
                        print("⚠️  No heading found, trying link element...")
                        # Try to find link element
                        try:
                            link = card.find_element(By.CSS_SELECTOR, "a")
                            course_title = link.text.strip()
                            course_link = link.get_attribute('href')
                            print(f"✅ Found title from link: '{course_title}'")
                            print(f"✅ Found link: '{course_link}'")
                        except NoSuchElementException:
                            print("⚠️  No link found, using card text...")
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
                            print("⚠️  No link found in card")
                    
                    # Try to extract provider from the card if available
                    try:
                        provider_element = card.find_element(By.CSS_SELECTOR, ".provider, .institution, .author")
                        provider = provider_element.text.strip()
                        print(f"✅ Found provider: '{provider}'")
                    except NoSuchElementException:
                        print(f"⚠️  No provider found, using default: '{provider}'")
                    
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
                        print(f"⚠️  Invalid result {i+1} - title: '{course_title}', link: '{course_link}'")
                        # Check if this is a "no results" message
                        if course_title and any(phrase in course_title.lower() for phrase in ["sorry", "no result", "not found"]):
                            print("📄 Card contains 'no results' message")
                        
                except Exception as e:
                    print(f"⚠️  Error processing card {i+1}: {e}")
                    continue
            
            # Sort by relevance score (highest first)
            results.sort(key=lambda x: x['relevance_score'], reverse=True)
            
            print(f"✅ Extracted {len(results)} results for {skill}")
            return results
                
        except Exception as e:
            print(f"❌ Error extracting card results: {e}")
            return []

    def get_fallback_course_data(self, skill: str) -> Dict[str, str]:
        """Get fallback course data when web scraping fails"""
        # Hardcoded fallback data for 4 portals
        fallback_courses = {
            "Prolog Programming": {
                "title": "Prolog Programming Course",
                "provider": "NDL",
                "duration": "12 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            },
            "OOPS": {
                "title": "Object Oriented Programming",
                "provider": "SkillIndiaDigital",
                "duration": "4 weeks",
                "link": "https://www.skillindiadigital.gov.in/courses"
            },
            "Python": {
                "title": "Python Programming",
                "provider": "Swayam",
                "duration": "8 weeks",
                "link": "https://swayam.gov.in/explorer"
            },
            "Machine Learning": {
                "title": "Machine Learning Fundamentals",
                "provider": "BharatSkills",
                "duration": "10 weeks",
                "link": "https://bharatskills.gov.in/"
            },
            "Deep Learning": {
                "title": "Deep Learning Course",
                "provider": "NDL",
                "duration": "12 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            },
            "Scikit-learn": {
                "title": "Machine Learning with Scikit-learn",
                "provider": "SkillIndiaDigital",
                "duration": "8 weeks",
                "link": "https://www.skillindiadigital.gov.in/courses"
            },
            "Java": {
                "title": "Java Programming",
                "provider": "SkillIndiaDigital",
                "duration": "10 weeks",
                "link": "https://www.skillindiadigital.gov.in/courses"
            },
            "React": {
                "title": "React Development",
                "provider": "SkillIndiaDigital",
                "duration": "6 weeks",
                "link": "https://www.skillindiadigital.gov.in/courses"
            },
            "AWS": {
                "title": "AWS Cloud Computing",
                "provider": "NDL",
                "duration": "8 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            },
            "Data Science": {
                "title": "Data Science Course",
                "provider": "NDL",
                "duration": "12 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            },
            "C++": {
                "title": "C++ Programming",
                "provider": "NDL",
                "duration": "10 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            },
            "SQL": {
                "title": "SQL Database Management",
                "provider": "NDL",
                "duration": "6 weeks",
                "link": "https://www.ndl.gov.in/he_search"
            }
        }
        
        if skill in fallback_courses:
            return fallback_courses[skill]
        
        # Generic fallback - alternate between the four portals
        import random
        portal = random.choice(["BharatSkills", "SkillIndiaDigital", "Swayam", "NDL"])
        if portal == "BharatSkills":
            link = "https://bharatskills.gov.in/"
        elif portal == "SkillIndiaDigital":
            link = "https://www.skillindiadigital.gov.in/courses"
        elif portal == "Swayam":
            link = "https://swayam.gov.in/explorer"
        else:
            link = "https://www.ndl.gov.in/he_search"
        
        return {
            "title": f"{skill} Course",
            "provider": portal,
            "duration": "8 weeks",
            "link": link
        }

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
            if len(word) > 3 and word in title_lower:  # Only consider words longer than 3 chars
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

    def generate_roadmap_new_format(self, candidate: Dict, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> str:
        """Generate roadmap in the new format with top 2 courses per skill"""
        report = []
        report.append("-------------------------------------------------")
        report.append(f"Company: {company['company_name']}")
        report.append(f"Candidate: {candidate['name']}")
        report.append("")
        report.append("Candidate Skills:")
        for skill in candidate['technical_skills']:
            report.append(f"- {skill}")
        report.append("")
        report.append("Company Requirements:")
        for requirement in company['internship_requirements']:
            report.append(f"- {requirement}")
        report.append("")
        report.append("Missing Skills:")
        
        for i, skill in enumerate(missing_skills, 1):
            report.append(f"{i}. {skill}")
            report.append("   Top Recommended Courses:")
            
            courses = skill_courses.get(skill, [])
            if not courses:
                report.append("   a) NA")
                report.append("      Provider: NA")
                report.append("      Link: NA")
                report.append("      Relevance Score: 0")
            else:
                for j, course in enumerate(courses, 1):
                    report.append(f"   {chr(97+j-1)}) {course['title']}")
                    report.append(f"      Provider: {course['provider']}")
                    report.append(f"      Link: {course['link']}")
                    report.append(f"      Relevance Score: {course['relevance_score']}")
            report.append("")
        
        # Generate timeline
        report.append("-------------------------------------------------")
        report.append("Suggested Roadmap:")
        timeline = self.generate_roadmap_timeline_new(skill_courses)
        report.append(timeline)
        report.append("-------------------------------------------------")
        
        return "\n".join(report)

    def generate_roadmap_new_format_with_resume(self, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> str:
        """Generate roadmap in new format for resume uploader"""
        report = []
        report.append("-------------------------------------------------")
        report.append(f"Company: {company['company_name']}")
        report.append("Candidate: Resume Uploader")
        report.append("")
        report.append("Missing Skills:")
        
        for i, skill in enumerate(missing_skills, 1):
            report.append(f"{i}. {skill}")
            report.append("   Top Recommended Courses:")
            
            courses = skill_courses.get(skill, [])
            if not courses:
                report.append("   a) NA")
                report.append("      Provider: NA")
                report.append("      Link: NA")
                report.append("      Relevance Score: 0")
            else:
                for j, course in enumerate(courses, 1):
                    report.append(f"   {chr(97+j-1)}) {course['title']}")
                    report.append(f"      Provider: {course['provider']}")
                    report.append(f"      Link: {course['link']}")
                    report.append(f"      Relevance Score: {course['relevance_score']}")
            report.append("")
        
        # Generate timeline
        report.append("-------------------------------------------------")
        report.append("Suggested Roadmap:")
        timeline = self.generate_roadmap_timeline_new(skill_courses)
        report.append(timeline)
        report.append("-------------------------------------------------")
        
        return "\n".join(report)

    def generate_roadmap_timeline_new(self, skill_courses: Dict[str, List[Dict[str, Any]]]) -> str:
        """Generate timeline suggestion based on course durations for new format"""
        if not skill_courses:
            return "- NA if unavailable"
        
        # Collect all courses with their durations
        all_courses = []
        for skill, courses in skill_courses.items():
            for course in courses:
                if course['title'] != 'NA':
                    all_courses.append({
                        'skill': skill,
                        'title': course['title'],
                        'duration': course['duration'],
                        'provider': course['provider']
                    })
        
        if not all_courses:
            return "- NA if unavailable"
        
        # Sort by duration (shortest first for parallelization)
        all_courses.sort(key=lambda x: self.parse_duration(x['duration']))
        
        timeline = []
        current_week = 1
        
        # Group courses by duration for parallel execution
        duration_groups = {}
        for course in all_courses:
            duration = course['duration']
            if duration not in duration_groups:
                duration_groups[duration] = []
            duration_groups[duration].append(course)
        
        # Generate timeline
        for duration, courses in duration_groups.items():
            weeks = self.parse_duration(duration)
            end_week = current_week + weeks - 1
            
            if len(courses) == 1:
                timeline.append(f"- Week {current_week}-{end_week}: {courses[0]['title']} ({courses[0]['provider']})")
            else:
                course_names = [f"{c['title']} ({c['provider']})" for c in courses]
                timeline.append(f"- Week {current_week}-{end_week}: {' & '.join(course_names)}")
            
            current_week = end_week + 1
        
        return "\n".join(timeline) if timeline else "- NA if unavailable"

    def parse_duration(self, duration_str: str) -> int:
        """Parse duration string to get number of weeks"""
        if not duration_str or duration_str == "NA":
            return 4  # Default 4 weeks
        
        # Extract number from strings like "4 weeks", "8-12 weeks", "12 weeks"
        import re
        numbers = re.findall(r'\d+', duration_str)
        if numbers:
            return int(numbers[0])
        return 4  # Default fallback

    def find_courses_for_missing_skills(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Find top 2 courses for each missing skill with relevance scoring"""
        skill_courses = {}
        
        for skill in missing_skills:
            print(f"\n🎯 Finding courses for: {skill}")
            
            all_courses = []
            
            # Search all portals for this skill
            for portal in self.portals:
                print(f"\n🌐 Searching {portal['name']}...")
                results = self.search_course_on_portal(portal, skill)
                
                if results:
                    print(f"✅ Found {len(results)} results on {portal['name']}")
                    all_courses.extend(results)
                else:
                    print(f"⚠️  No results found on {portal['name']}")
                
                time.sleep(2)  # Be respectful to servers
            
            # If no courses found, use fallback
            if not all_courses:
                print(f"⚠️  No courses found for {skill}, using fallback data")
                fallback = self.get_fallback_course_data(skill)
                all_courses = [{
                    "title": fallback['title'],
                    "provider": fallback['provider'],
                    "duration": fallback['duration'],
                    "link": fallback['link'],
                    "relevance_score": 1  # Give fallback a low score
                }]
            
            # Sort by relevance score (highest first) and take top 2
            all_courses.sort(key=lambda x: x['relevance_score'], reverse=True)
            top_courses = all_courses[:2]  # Take top 2 courses
            
            skill_courses[skill] = top_courses
            print(f"📋 Selected top {len(top_courses)} courses for {skill}")
            
            for i, course in enumerate(top_courses):
                print(f"   {i+1}. {course['title']} (Score: {course['relevance_score']})")
        
        return skill_courses

    def generate_roadmap_timeline(self, courses: List[Dict[str, Any]]) -> str:
        """Generate timeline suggestion based on course durations"""
        if not courses:
            return "NA if unavailable"
        
        # Sort courses by duration (shortest first)
        sorted_courses = sorted(courses, key=lambda x: int(x['duration'].split()[0]))
        
        timeline = []
        current_week = 1
        
        for course in sorted_courses:
            duration_weeks = int(course['duration'].split()[0])
            end_week = current_week + duration_weeks - 1
            
            timeline.append(f"Week {current_week}–{end_week}: Complete {course['skill']} ({course['duration']})")
            current_week = end_week + 1
        
        return "\n".join(timeline)

    def generate_recommendation_report(self, company_name: str, candidate_name: str, 
                                     candidate_skills: List[str], company_requirements: List[str],
                                     missing_skills: List[str], courses: List[Dict[str, Any]]) -> str:
        """Generate the final recommendation report"""
        
        # Generate timeline
        timeline = self.generate_roadmap_timeline(courses)
        
        # Build the report
        report = f"""
-------------------------------------------------
Company: {company_name}
Candidate: {candidate_name}

Candidate Skills:
{chr(10).join(f"- {skill}" for skill in candidate_skills)}

Company Requirements:
{chr(10).join(f"- {req}" for req in company_requirements)}

Missing Skills:
"""
        
        for i, course in enumerate(courses, 1):
            report += f"""
{i}. {course['skill']}
   Course Title: {course['title']}
   Provider: {course['provider']}
   Duration: {course['duration']}
   Link: {course['link']}
"""
        
        report += f"""
-------------------------------------------------
Suggested Roadmap:
{timeline}
-------------------------------------------------
"""
        
        return report

    def recommend_internship_with_resume(self, company_id: int, parsed_resume) -> str:
        """Generate internship recommendation using parsed resume data"""
        try:
            # Load database
            data = self.load_database()
            
            # Find company
            company = next((c for c in data['companies'] if c['id'] == company_id), None)
            
            if not company:
                return f"❌ Company with ID {company_id} not found"
            
            # Extract skills from parsed resume
            candidate_skills = [skill['skill'] for skill in parsed_resume.skills]
            company_requirements = company['internship_requirements']
            
            # Find missing skills
            missing_skills = self.find_missing_skills(candidate_skills, company_requirements)
            
            if not missing_skills:
                return f"""
-------------------------------------------------
Company: {company['company_name']}
Candidate: Resume Uploader

✅ Perfect Match! No missing skills found.
Your resume shows all required skills for this internship.
-------------------------------------------------
"""
            
            # Find courses for missing skills
            skill_courses = self.find_courses_for_missing_skills(missing_skills)
            
            # Generate report in new format
            report = self.generate_roadmap_new_format_with_resume(
                company,
                missing_skills,
                skill_courses
            )
            
            return report
            
        except Exception as e:
            return f"❌ Error generating recommendation: {str(e)}"
        finally:
            if self.driver:
                self.driver.quit()

    def recommend_internship(self, company_id: int, candidate_id: int) -> str:
        """Main method to generate internship recommendation"""
        try:
            # Load database
            data = self.load_database()
            
            # Find company and candidate
            company = next((c for c in data['companies'] if c['id'] == company_id), None)
            candidate = next((c for c in data['candidates'] if c['id'] == candidate_id), None)
            
            if not company:
                return f"❌ Company with ID {company_id} not found"
            
            if not candidate:
                return f"❌ Candidate with ID {candidate_id} not found"
            
            # Extract skills
            candidate_skills = list(candidate['technical_skills'].keys())
            company_requirements = company['internship_requirements']
            
            # Find missing skills
            missing_skills = self.find_missing_skills(candidate_skills, company_requirements)
            
            if not missing_skills:
                return f"""
-------------------------------------------------
Company: {company['company_name']}
Candidate: {candidate['name']}

✅ Perfect Match! No missing skills found.
Candidate has all required skills for this internship.
-------------------------------------------------
"""
            
            # Find courses for missing skills
            skill_courses = self.find_courses_for_missing_skills(missing_skills)
            
            # Generate report in new format
            report = self.generate_roadmap_new_format(
                candidate,
                company,
                missing_skills,
                skill_courses
            )
            
            return report
            
        except Exception as e:
            return f"❌ Error generating recommendation: {str(e)}"
        finally:
            if self.driver:
                self.driver.quit()

    def __del__(self):
        """Cleanup WebDriver"""
        if self.driver:
            self.driver.quit()

def main():
    """Test the recommendation system"""
    recommender = InternshipRecommender()
    
    # Test with Google (ID: 1) and Priya Sharma (ID: 1)
    result = recommender.recommend_internship(1, 1)
    print(result)

if __name__ == "__main__":
    main()
