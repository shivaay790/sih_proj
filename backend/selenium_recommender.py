#!/usr/bin/env python3
"""
Selenium-based Recommender using actual web scraping
Combines selenium_scraper.py with structured data format
"""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from smart_selenium_scraper import SmartGovernmentScraper

class SeleniumRecommender:
    def __init__(self):
        self.scraper = None
        # Initialize scraper when needed to avoid driver issues
        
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

    def find_courses_for_missing_skills(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Find courses for missing skills using selenium scraping"""
        print("\n" + "="*60)
        print("🔍 FINDING COURSES FOR MISSING SKILLS (Selenium)")
        print("="*60)
        print(f"📋 Missing Skills: {missing_skills}")
        print("="*60)
        
        # Use the selenium scraping method
        skill_courses = self.scrape_courses_for_skills(missing_skills)
        
        print(f"📊 Total skills processed: {len(skill_courses)}")
        for skill, courses in skill_courses.items():
            print(f"   - {skill}: {len(courses)} courses found")
        
        return skill_courses

    def scrape_courses_for_skills(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Use selenium scraper to find courses for missing skills"""
        skill_courses = {}
        
        print("\n" + "="*60)
        print("🔍 SELENIUM WEB SCRAPING FOR COURSES")
        print("="*60)
        print(f"📋 Missing Skills to Scrape: {missing_skills}")
        print("="*60)
        
        try:
            # Initialize scraper
            print("🚀 Initializing Smart Selenium WebDriver...")
            self.scraper = SmartGovernmentScraper()
            
            if self.scraper.driver is None:
                print("❌ WebDriver failed to initialize, using fallback data")
                return self._get_fallback_courses(missing_skills)
            
            print("✅ WebDriver initialized successfully")
            
            # Use the robust scraper to get all results at once
            print(f"\n🎯 Scraping courses for all skills: {missing_skills}")
            scraping_results = self.scraper.scrape_courses(missing_skills)
            
            # Process results
            for result in scraping_results:
                skill = result['skill']
                course_data = {
                    "title": f"{skill} Course",
                    "url": result['course_url'],
                    "provider": result['site'],
                    "duration": result['duration'],
                    "relevance_score": 8,  # High score for scraped courses
                    "description": f"Learn {skill} from {result['site']}",
                    "platform": result['site']
                }
                
                if skill not in skill_courses:
                    skill_courses[skill] = []
                skill_courses[skill].append(course_data)
                print(f"   ✅ Found course for {skill}: {result['course_url']}")
            
            # Add fallback for any missing skills
            for skill in missing_skills:
                if skill not in skill_courses or not skill_courses[skill]:
                    print(f"   🔄 No courses found via scraping, using fallback for {skill}")
                    fallback_course = self._get_fallback_course_for_skill(skill)
                    skill_courses[skill] = [fallback_course]
            
            print("\n" + "="*60)
            print("✅ SELENIUM SCRAPING COMPLETED")
            print("="*60)
            
        except Exception as e:
            print(f"❌ Error during selenium scraping: {e}")
            print("🔄 Falling back to hardcoded courses")
            return self._get_fallback_courses(missing_skills)
        
        finally:
            # Clean up WebDriver
            if self.scraper and self.scraper.driver:
                self.scraper.driver.quit()
                print("🔒 WebDriver closed")
        
        return skill_courses

    def _extract_site_name(self, site_url: str) -> str:
        """Extract site name from URL"""
        if "swayam.gov.in" in site_url:
            return "SWAYAM"
        elif "skillindiadigital.gov.in" in site_url:
            return "Skill India Digital"
        elif "ndl.gov.in" in site_url:
            return "National Digital Library"
        elif "nptel.ac.in" in site_url:
            return "NPTEL"
        else:
            return "Government Portal"

    def _get_fallback_course_for_skill(self, skill: str) -> Dict[str, Any]:
        """Get fallback course data for a skill"""
        fallback_courses = {
            "Prolog Programming": {
                "title": "Prolog Programming Course",
                "url": "https://www.ndl.gov.in/he_search",
                "provider": "National Digital Library",
                "duration": "12 weeks"
            },
            "OOPS": {
                "title": "Object Oriented Programming",
                "url": "https://www.skillindiadigital.gov.in/courses",
                "provider": "Skill India Digital",
                "duration": "4 weeks"
            },
            "Python": {
                "title": "Python Programming",
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
                "duration": "8 weeks"
            },
            "Machine Learning": {
                "title": "Machine Learning Fundamentals",
                "url": "https://nptel.ac.in/courses",
                "provider": "NPTEL",
                "duration": "10 weeks"
            },
            "Deep Learning": {
                "title": "Deep Learning Course",
                "url": "https://www.ndl.gov.in/he_search",
                "provider": "National Digital Library",
                "duration": "12 weeks"
            },
            "Scikit-learn": {
                "title": "Machine Learning with Scikit-learn",
                "url": "https://www.skillindiadigital.gov.in/courses",
                "provider": "Skill India Digital",
                "duration": "8 weeks"
            },
            "Java": {
                "title": "Java Programming",
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
                "duration": "10 weeks"
            },
            "React": {
                "title": "React Development",
                "url": "https://www.skillindiadigital.gov.in/courses",
                "provider": "Skill India Digital",
                "duration": "6 weeks"
            },
            "AWS": {
                "title": "AWS Cloud Computing",
                "url": "https://nptel.ac.in/courses",
                "provider": "NPTEL",
                "duration": "8 weeks"
            },
            "Data Science": {
                "title": "Data Science Course",
                "url": "https://www.ndl.gov.in/he_search",
                "provider": "National Digital Library",
                "duration": "12 weeks"
            },
            "C++": {
                "title": "C++ Programming",
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
                "duration": "10 weeks"
            },
            "SQL": {
                "title": "SQL Database Management",
                "url": "https://www.ndl.gov.in/he_search",
                "provider": "National Digital Library",
                "duration": "6 weeks"
            }
        }
        
        if skill in fallback_courses:
            course_data = fallback_courses[skill].copy()
            course_data["relevance_score"] = 5  # Lower score for fallback
            course_data["description"] = f"Learn {skill} from {course_data['provider']}"
            course_data["platform"] = course_data["provider"]
            return course_data
        else:
            # Generic fallback
            return {
                "title": f"{skill} Course",
                "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+course+government",
                "provider": "Various Government Sites",
                "duration": "8 weeks",
                "relevance_score": 3,
                "description": f"Search for {skill} courses on government education portals",
                "platform": "Various"
            }

    def _get_fallback_courses(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Get fallback courses for all missing skills"""
        skill_courses = {}
        for skill in missing_skills:
            skill_courses[skill] = [self._get_fallback_course_for_skill(skill)]
        return skill_courses

    def generate_structured_roadmap_with_resume(self, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for resume uploader"""
        print("=" * 60)
        print("🏗️  STARTING generate_structured_roadmap_with_resume (Selenium)")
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
                        "url": course['url'],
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
            "roadmapTitle": f"{company['company_name']} Internship Skill Development Roadmap (Selenium Scraped)",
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
        print("✅ COMPLETED generate_structured_roadmap_with_resume (Selenium)")
        print("=" * 60)
        
        return structured_data

    def generate_structured_roadmap(self, candidate: Dict, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for database candidate"""
        print("=" * 60)
        print("🏗️  STARTING generate_structured_roadmap (Selenium)")
        print("=" * 60)
        print(f"👤 Candidate: {candidate['name']}")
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
                        "url": course['url'],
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
            "roadmapTitle": f"{company['company_name']} Internship Skill Development Roadmap (Selenium Scraped)",
            "generatedAt": datetime.now().isoformat() + "Z",
            "company": {
                "name": company['company_name'],
                "requirements": company['internship_requirements']
            },
            "candidate": {
                "name": candidate['name'],
                "skills": list(candidate.get('technical_skills', {}).keys())
            },
            "recommendations": recommendations,
            "summary": f"Complete {len(missing_skills)} skills to meet {company['company_name']} requirements",
            "totalSteps": len(recommendations)
        }
        
        print(f"📊 Generated structured data with {len(recommendations)} recommendations")
        print("=" * 60)
        print("✅ COMPLETED generate_structured_roadmap (Selenium)")
        print("=" * 60)
        
        return structured_data

    def recommend_internship_with_resume(self, company_id: int, parsed_resume) -> Dict[str, Any]:
        """Generate internship recommendation using parsed resume data (Selenium version)"""
        print("=" * 80)
        print("🚀 STARTING recommend_internship_with_resume (Selenium)")
        print("=" * 80)
        print(f"📋 Company ID: {company_id}")
        print(f"📄 Parsed resume data: {parsed_resume}")
        
        try:
            # Load database
            print("📚 Loading database...")
            data = self.load_database()
            print(f"✅ Database loaded with {len(data.get('companies', []))} companies")
            
            # Find company
            print(f"🔍 Finding company with ID {company_id}...")
            company = next((c for c in data['companies'] if c['id'] == company_id), None)
            
            if not company:
                print(f"❌ Company with ID {company_id} not found")
                return {"error": f"Company with ID {company_id} not found"}
            
            print(f"✅ Found company: {company['company_name']}")
            print(f"🏢 Company requirements: {company['internship_requirements']}")
            
            # Extract skills from parsed resume
            candidate_skills = [skill['skill'] for skill in parsed_resume.skills]
            company_requirements = company['internship_requirements']
            print(f"👤 Candidate skills from resume: {candidate_skills}")
            print(f"🎯 Company requirements: {company_requirements}")
            
            # Find missing skills
            print("🔍 Finding missing skills...")
            missing_skills = self.find_missing_skills(candidate_skills, company_requirements)
            print(f"❌ Missing skills identified: {missing_skills}")
            
            if not missing_skills:
                print("✅ No missing skills - perfect match!")
                return {
                    "roadmapTitle": f"{company['company_name']} Internship - Perfect Match!",
                    "generatedAt": datetime.now().isoformat() + "Z",
                    "company": {"name": company['company_name'], "requirements": company['internship_requirements']},
                    "candidate": {"name": "Resume Uploader", "skills": candidate_skills},
                    "recommendations": [],
                    "summary": "Perfect Match! No missing skills found. Your resume shows all required skills for this internship.",
                    "totalSteps": 0
                }
            
            # Scrape courses for missing skills using Selenium
            print("🕷️ Scraping courses for missing skills using Selenium...")
            skill_courses = self.scrape_courses_for_skills(missing_skills)
            print(f"📖 Found courses for skills: {list(skill_courses.keys())}")
            
            # Generate structured roadmap
            print("📝 Generating structured roadmap...")
            structured_data = self.generate_structured_roadmap_with_resume(
                company,
                missing_skills,
                skill_courses
            )
            
            print("=" * 80)
            print("✅ COMPLETED recommend_internship_with_resume (Selenium)")
            print("=" * 80)
            return structured_data
            
        except Exception as e:
            print(f"❌ Error in recommend_internship_with_resume: {str(e)}")
            return {"error": f"Error generating recommendation: {str(e)}"}

def main():
    """Test the selenium recommendation system"""
    recommender = SeleniumRecommender()
    
    # Test with a mock resume and company
    class MockResume:
        def __init__(self):
            self.skills = [
                {"skill": "Python"},
                {"skill": "Machine Learning"}
            ]
    
    mock_resume = MockResume()
    result = recommender.recommend_internship_with_resume(1, mock_resume)
    print("Test result:", result)

if __name__ == "__main__":
    main()
