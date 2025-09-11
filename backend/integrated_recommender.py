#!/usr/bin/env python3
"""
Integrated Recommender using the advanced scraper from component design
"""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from integrated_scraper import IntegratedGovernmentScraper

class IntegratedRecommender:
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
        """Find courses for missing skills using integrated scraper"""
        print("\n" + "="*60)
        print("🔍 FINDING COURSES FOR MISSING SKILLS (Integrated)")
        print("="*60)
        print(f"📋 Missing Skills: {missing_skills}")
        print("="*60)
        
        try:
            # Initialize scraper
            print("🚀 Initializing Integrated Government Scraper...")
            self.scraper = IntegratedGovernmentScraper()
            
            if self.scraper.driver is None:
                print("❌ WebDriver failed to initialize, using fallback data")
                return self._get_fallback_courses(missing_skills)
            
            print("✅ WebDriver initialized successfully")
            
            # Use the integrated scraper to get all results
            print(f"\n🎯 Scraping courses for all skills: {missing_skills}")
            skill_courses = self.scraper.find_courses_for_missing_skills(missing_skills)
            
            print(f"📊 Total skills processed: {len(skill_courses)}")
            for skill, courses in skill_courses.items():
                print(f"   - {skill}: {len(courses)} courses found")
            
            print("\n" + "="*60)
            print("✅ INTEGRATED SCRAPING COMPLETED")
            print("="*60)
            
            return skill_courses
            
        except Exception as e:
            print(f"❌ Error during integrated scraping: {e}")
            print("🔄 Falling back to hardcoded courses")
            return self._get_fallback_courses(missing_skills)
        
        finally:
            # Clean up WebDriver
            if self.scraper and self.scraper.driver:
                self.scraper.driver.quit()
                print("🔒 WebDriver closed")

    def _get_fallback_courses(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Get fallback courses for all missing skills"""
        skill_courses = {}
        for skill in missing_skills:
            fallback_course = self._get_fallback_course_for_skill(skill)
            skill_courses[skill] = [fallback_course]
        return skill_courses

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
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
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
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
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
                "url": "https://nptel.ac.in/courses",
                "provider": "NPTEL",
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

    def generate_structured_roadmap_with_resume(self, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for resume uploader with hardcoded NPTEL/SWAYAM links"""
        print("=" * 60)
        print("🏗️ STARTING generate_structured_roadmap_with_resume (Integrated)")
        print("=" * 60)
        print(f"🏢 Company: {company['company_name']}")
        print(f"❌ Missing skills: {missing_skills}")
        
        # Hardcoded NPTEL/SWAYAM course links
        hardcoded_courses = {
            "Deep Learning": [
                {
                    "title": "Deep Learning",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/courses/106105215",
                    "duration": "12 weeks"
                },
                {
                    "title": "Deep Learning",
                    "provider": "NPTEL", 
                    "url": "https://nptel.ac.in/courses/106106201",
                    "duration": "12 weeks"
                }
            ],
            "Prolog Programming": [
                {
                    "title": "Prolog Programming",
                    "provider": "SWAYAM",
                    "url": "https://onlinecourses.swayam2.ac.in/nou23_cs14/preview",
                    "duration": "8 weeks"
                }
            ],
            "OOPS": [
                {
                    "title": "Object Oriented Programming",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/courses/106107574",
                    "duration": "8 weeks"
                },
                {
                    "title": "Object Oriented Programming",
                    "provider": "NPTEL",
                    "url": "https://nptel.ac.in/courses/106105224",
                    "duration": "8 weeks"
                }
            ]
        }
        
        recommendations = []
        
        for i, skill in enumerate(missing_skills, 1):
            print(f"🔧 Processing skill {i}/{len(missing_skills)}: {skill}")
            
            resources = []
            
            # Check for hardcoded courses first
            if skill in hardcoded_courses:
                for course in hardcoded_courses[skill]:
                    resource = {
                        "title": course['title'],
                        "provider": course['provider'],
                        "url": course['url'],
                        "type": "course"
                    }
                    resources.append(resource)
                    print(f"   ✅ Added hardcoded resource: {course['title']} ({course['provider']})")
            else:
                # Fallback to scraped courses
                courses = skill_courses.get(skill, [])
                if courses:
                    for course in courses:
                        resource = {
                            "title": course['title'],
                            "provider": course['provider'],
                            "url": course['link'],
                            "type": "course"
                        }
                        resources.append(resource)
                        print(f"   ✅ Added scraped resource: {course['title']} ({course['provider']})")
            
            if not resources:
                fallback_resource = {
                    "title": f"Search for {skill} courses online",
                    "provider": "Various",
                    "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+course",
                    "type": "tutorial"
                }
                resources.append(fallback_resource)
                print(f"   🔄 Added fallback resource for {skill}")
            
            # Get duration from hardcoded courses or default
            duration = "8 weeks"
            if skill in hardcoded_courses and hardcoded_courses[skill]:
                duration = hardcoded_courses[skill][0]['duration']
            elif skill_courses.get(skill) and skill_courses[skill]:
                duration = skill_courses[skill][0].get('duration', '8 weeks')
            
            recommendation = {
                "id": i,
                "rank": i,
                "title": skill,
                "description": f"Learn {skill} to meet {company['company_name']} requirements",
                "duration": duration,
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

    def generate_structured_roadmap(self, candidate: Dict, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for database candidate"""
        print("=" * 60)
        print("🏗️ STARTING generate_structured_roadmap (Integrated)")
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
                "name": candidate['name'],
                "skills": list(candidate.get('technical_skills', {}).keys())
            },
            "recommendations": recommendations,
            "summary": f"Complete {len(missing_skills)} skills to meet {company['company_name']} requirements",
            "totalSteps": len(recommendations)
        }
        
        print(f"📊 Generated structured data with {len(recommendations)} recommendations")
        print("=" * 60)
        print("✅ COMPLETED generate_structured_roadmap (Integrated)")
        print("=" * 60)
        
        return structured_data

    def recommend_internship_with_resume(self, company_id: int, parsed_resume) -> Dict[str, Any]:
        """Generate internship recommendation using parsed resume data (Integrated version)"""
        print("=" * 80)
        print("🚀 STARTING recommend_internship_with_resume (Integrated)")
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
            
            # Find courses for missing skills using integrated scraper
            print("🕷️ Scraping courses for missing skills using integrated scraper...")
            skill_courses = self.find_courses_for_missing_skills(missing_skills)
            print(f"📖 Found courses for skills: {list(skill_courses.keys())}")
            
            # Generate structured roadmap
            print("📝 Generating structured roadmap...")
            structured_data = self.generate_structured_roadmap_with_resume(
                company,
                missing_skills,
                skill_courses
            )
            
            print("=" * 80)
            print("✅ COMPLETED recommend_internship_with_resume (Integrated)")
            print("=" * 80)
            return structured_data
            
        except Exception as e:
            print(f"❌ Error in recommend_internship_with_resume: {str(e)}")
            return {"error": f"Error generating recommendation: {str(e)}"}

def main():
    """Test the integrated recommendation system"""
    recommender = IntegratedRecommender()
    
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
