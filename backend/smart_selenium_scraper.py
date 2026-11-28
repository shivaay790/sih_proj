#!/usr/bin/env python3
"""
Smart Selenium scraper that finds actual input boxes and processes anchor tags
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
import os
from dotenv import load_dotenv

load_dotenv()

class SmartGovernmentScraper:
    def __init__(self):
        self.driver = None
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.setup_driver()
        
        # Government sites to search
        self.sites = [
            {
                "name": "SWAYAM",
                "url": "https://swayam.gov.in/explorer",
                "search_keywords": ["search", "course", "find", "explore"]
            },
            {
                "name": "National Digital Library", 
                "url": "https://www.ndl.gov.in/he_search",
                "search_keywords": ["search", "find", "query", "look"]
            },
            {
                "name": "NPTEL",
                "url": "https://nptel.ac.in/courses",
                "search_keywords": ["search", "course", "find", "explore"]
            }
        ]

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
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        try:
            try:
                from webdriver_manager.chrome import ChromeDriverManager
                service = Service(ChromeDriverManager().install())
            except ImportError:
                service = Service()
            
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            print("✅ Smart Chrome WebDriver initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize Chrome WebDriver: {e}")
            raise

    def find_search_input(self, site_info):
        """Find the actual search input box on the page"""
        print(f"🔍 Looking for search input on {site_info['name']}...")
        
        # Wait for page to load
        WebDriverWait(self.driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        time.sleep(2)
        
        # Get all input elements
        all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
        print(f"   Found {len(all_inputs)} input elements")
        
        # Look for search-related inputs
        search_inputs = []
        for input_elem in all_inputs:
            try:
                # Check various attributes for search-related text
                input_type = input_elem.get_attribute("type") or ""
                placeholder = input_elem.get_attribute("placeholder") or ""
                name = input_elem.get_attribute("name") or ""
                id_attr = input_elem.get_attribute("id") or ""
                class_name = input_elem.get_attribute("class") or ""
                
                # Combine all text for analysis
                all_text = f"{input_type} {placeholder} {name} {id_attr} {class_name}".lower()
                
                # Check if it contains search-related keywords
                for keyword in site_info['search_keywords']:
                    if keyword in all_text:
                        search_inputs.append({
                            'element': input_elem,
                            'type': input_type,
                            'placeholder': placeholder,
                            'name': name,
                            'id': id_attr,
                            'class': class_name,
                            'score': all_text.count(keyword)
                        })
                        break
                
                # Also check for text inputs that might be search boxes
                if input_type in ['text', 'search'] and any(keyword in all_text for keyword in ['search', 'find', 'query']):
                    search_inputs.append({
                        'element': input_elem,
                        'type': input_type,
                        'placeholder': placeholder,
                        'name': name,
                        'id': id_attr,
                        'class': class_name,
                        'score': 1
                    })
                    
            except Exception as e:
                continue
        
        # Sort by score and return the best match
        search_inputs.sort(key=lambda x: x['score'], reverse=True)
        
        if search_inputs:
            best_input = search_inputs[0]
            print(f"   ✅ Found search input: {best_input['type']} - {best_input['placeholder'] or best_input['name'] or best_input['id']}")
            return best_input['element']
        else:
            print(f"   ⚠️ No search input found, trying generic text inputs...")
            # Fallback to any visible text input
            for input_elem in all_inputs:
                try:
                    if input_elem.is_displayed() and input_elem.is_enabled():
                        input_type = input_elem.get_attribute("type") or ""
                        if input_type in ['text', 'search']:
                            print(f"   ✅ Using fallback text input")
                            return input_elem
                except:
                    continue
        
        print(f"   ❌ No suitable search input found")
        return None

    def find_submit_button(self):
        """Find the submit button for the search"""
        print(f"   🔍 Looking for submit button...")
        
        # Try different button selectors
        button_selectors = [
            "button[type='submit']",
            "input[type='submit']",
            "button",
            "input[value*='Search']",
            "input[value*='search']",
            "input[value*='Find']",
            "input[value*='find']"
        ]
        
        for selector in button_selectors:
            try:
                buttons = self.driver.find_elements(By.CSS_SELECTOR, selector)
                for button in buttons:
                    if button.is_displayed() and button.is_enabled():
                        button_text = button.get_attribute("value") or button.text or ""
                        print(f"   ✅ Found submit button: {button_text}")
                        return button
            except:
                continue
        
        print(f"   ⚠️ No submit button found")
        return None

    def get_all_anchor_tags(self):
        """Get all anchor tags from the page"""
        print(f"   🔍 Collecting all anchor tags...")
        
        try:
            # Wait for page to load after search
            time.sleep(3)
            
            # Get all anchor tags
            anchor_tags = self.driver.find_elements(By.TAG_NAME, "a")
            print(f"   Found {len(anchor_tags)} anchor tags")
            
            # Filter for valid links
            valid_links = []
            for anchor in anchor_tags:
                try:
                    href = anchor.get_attribute('href')
                    text = anchor.text.strip()
                    
                    if href and href.startswith('http') and not href.endswith('#'):
                        valid_links.append({
                            'url': href,
                            'text': text,
                            'element': anchor
                        })
                except:
                    continue
            
            print(f"   Found {len(valid_links)} valid links")
            return valid_links
            
        except Exception as e:
            print(f"   ❌ Error collecting anchor tags: {e}")
            return []

    def extract_page_content(self, url):
        """Extract content from a page"""
        try:
            print(f"      📄 Extracting content from: {url}")
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            time.sleep(2)
            
            # Get page content
            title = self.driver.title
            body_text = self.driver.find_element(By.TAG_NAME, "body").text
            
            return {
                'url': url,
                'title': title,
                'content': body_text[:2000]  # Limit content length
            }
            
        except Exception as e:
            print(f"      ❌ Error extracting content from {url}: {e}")
            return None

    def analyze_with_gemini(self, skill, page_contents):
        """Analyze page contents with Gemini to find relevant courses"""
        if not self.gemini_api_key:
            print(f"      ⚠️ No Gemini API key, skipping analysis")
            return None
        
        try:
            print(f"      🤖 Analyzing {len(page_contents)} pages with Gemini...")
            
            # Prepare content for Gemini
            content_text = ""
            for i, content in enumerate(page_contents):
                if content:
                    content_text += f"\n--- Page {i+1} ---\n"
                    content_text += f"URL: {content['url']}\n"
                    content_text += f"Title: {content['title']}\n"
                    content_text += f"Content: {content['content']}\n"
            
            # Create Gemini prompt
            prompt = f"""
            Analyze these web pages from government education sites to find the most relevant course for learning "{skill}".
            
            Pages to analyze:
            {content_text}
            
            Please identify the most relevant course URL and provide:
            1. The best course URL for learning {skill}
            2. A brief description of why it's relevant
            3. The course title if available
            
            Respond in JSON format:
            {{
                "best_course_url": "url_here",
                "relevance_score": 8,
                "description": "Why this course is relevant",
                "course_title": "Course title if available"
            }}
            """
            
            # Call Gemini API
            model_name = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
            headers = {
                "Content-Type": "application/json",
            }
            data = {
                "contents": [{
                    "parts": [{"text": prompt}]
                }]
            }
            
            response = requests.post(f"{url}?key={self.gemini_api_key}", headers=headers, json=data)
            
            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and result['candidates']:
                    content = result['candidates'][0]['content']['parts'][0]['text']
                    print(f"      ✅ Gemini analysis completed")
                    return content
                else:
                    print(f"      ⚠️ No content in Gemini response")
                    return None
            else:
                print(f"      ❌ Gemini API error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"      ❌ Error with Gemini analysis: {e}")
            return None

    def search_site(self, site_info, skill):
        """Search a specific site for a skill"""
        try:
            print(f"\n🔍 Searching {site_info['name']} for '{skill}'")
            print(f"   URL: {site_info['url']}")
            
            # Navigate to site
            self.driver.get(site_info['url'])
            
            # Find search input
            search_input = self.find_search_input(site_info)
            if not search_input:
                print(f"   ❌ Could not find search input on {site_info['name']}")
                return None
            
            # Enter search term
            print(f"   ⌨️ Typing '{skill}' in search box...")
            search_input.clear()
            search_input.send_keys(skill)
            time.sleep(1)
            
            # Find and click submit button
            submit_button = self.find_submit_button()
            if submit_button:
                print(f"   🔘 Clicking submit button...")
                submit_button.click()
            else:
                print(f"   ⌨️ Pressing Enter...")
                search_input.submit()
            
            # Wait for results
            time.sleep(3)
            
            # Get all anchor tags
            anchor_tags = self.get_all_anchor_tags()
            if not anchor_tags:
                print(f"   ⚠️ No anchor tags found")
                return None
            
            # Take first 3 links and extract content
            print(f"   📄 Extracting content from top 3 links...")
            page_contents = []
            for i, link in enumerate(anchor_tags[:3]):
                content = self.extract_page_content(link['url'])
                if content:
                    page_contents.append(content)
            
            if not page_contents:
                print(f"   ⚠️ No content extracted")
                return None
            
            # Analyze with Gemini
            gemini_result = self.analyze_with_gemini(skill, page_contents)
            
            if gemini_result:
                try:
                    import json
                    result_data = json.loads(gemini_result)
                    print(f"   ✅ Found relevant course: {result_data.get('best_course_url', 'N/A')}")
                    return result_data.get('best_course_url')
                except:
                    print(f"   ⚠️ Could not parse Gemini result")
                    return anchor_tags[0]['url']  # Fallback to first link
            else:
                print(f"   ⚠️ Gemini analysis failed, using first link")
                return anchor_tags[0]['url']
                
        except Exception as e:
            print(f"   ❌ Error searching {site_info['name']}: {e}")
            return None

    def search_skill(self, skill):
        """Search for a skill across all sites"""
        print(f"\n🎯 Searching for skill: {skill}")
        print("=" * 60)
        
        for site in self.sites:
            result = self.search_site(site, skill)
            if result:
                return {
                    'skill': skill,
                    'course_url': result,
                    'site': site['name'],
                    'duration': "8 weeks"
                }
            
            # Add delay between sites
            time.sleep(2)
        
        # Fallback if no results found
        print(f"⚠️ No courses found for '{skill}' on any site")
        return {
            'skill': skill,
            'course_url': f"https://www.google.com/search?q={skill.replace(' ', '+')}+course+government",
            'site': "Google Search (fallback)",
            'duration': "8 weeks"
        }

    def scrape_courses(self, skills):
        """Scrape courses for multiple skills"""
        results = []
        
        for skill in skills:
            result = self.search_skill(skill)
            results.append(result)
            time.sleep(3)  # Delay between skills
        
        return results

    def run(self, skills=None):
        """Main execution method"""
        try:
            print("🚀 Starting Smart Government Course Scraper")
            print("=" * 60)
            
            if skills is None:
                skills = ["Python", "Machine Learning"]
            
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
    """Test the smart scraper"""
    scraper = SmartGovernmentScraper()
    
    # Test with some skills
    test_skills = ["Python", "Machine Learning"]
    results = scraper.run(test_skills)
    
    print(f"\n🎉 Test completed with {len(results)} results")

if __name__ == "__main__":
    main()
