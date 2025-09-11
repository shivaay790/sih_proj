#!/usr/bin/env python3
"""
Simple Recommender using hardcoded government course links
Based on simple_scraper.py approach
"""

import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

class SimpleRecommender:
    def __init__(self):
        # Government course links for the 4 main education sites (NO BHARATSKILLS)
        # Using only: SWAYAM, Skill India Digital, NDL, and NPTEL
        self.course_links = {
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
                "url": "https://www.skillindiadigital.gov.in/courses",
                "provider": "Skill India Digital",
                "duration": "8 weeks"
            },
            "Machine Learning": {
                "title": "Machine Learning Fundamentals",
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
                "duration": "10 weeks"
            },
            "Deep Learning": {
                "title": "Deep Learning Course",
                "url": "https://nptel.ac.in/courses",
                "provider": "NPTEL",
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
            },
            "ML": {
                "title": "Machine Learning Course",
                "url": "https://swayam.gov.in/explorer",
                "provider": "SWAYAM",
                "duration": "10 weeks"
            },
            "DL": {
                "title": "Deep Learning Course",
                "url": "https://nptel.ac.in/courses",
                "provider": "NPTEL",
                "duration": "12 weeks"
            }
        }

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

    def get_course_for_skill(self, skill: str) -> Dict[str, Any]:
        """Get course data for a specific skill from hardcoded links"""
        if skill in self.course_links:
            course_data = self.course_links[skill].copy()
            course_data["relevance_score"] = 8  # High relevance for hardcoded courses
            course_data["description"] = f"Learn {skill} from {course_data['provider']}"
            return course_data
        else:
            # Fallback for unknown skills
            return {
                "title": f"{skill} Course",
                "url": f"https://www.google.com/search?q={skill.replace(' ', '+')}+course+government",
                "provider": "Various Government Sites",
                "duration": "8 weeks",
                "relevance_score": 5,
                "description": f"Search for {skill} courses on government education portals"
            }

    def find_courses_for_missing_skills(self, missing_skills: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Find courses for each missing skill using hardcoded links"""
        skill_courses = {}
        
        print("\n" + "="*60)
        print("🔍 SIMPLE COURSE SEARCH (Hardcoded Links)")
        print("="*60)
        print(f"📋 Missing Skills: {missing_skills}")
        print("="*60)
        
        for skill in missing_skills:
            print(f"\n🎯 Finding course for: {skill}")
            course_data = self.get_course_for_skill(skill)
            skill_courses[skill] = [course_data]
            print(f"✅ Found: {course_data['title']} ({course_data['provider']})")
        
        print("\n" + "="*60)
        print("✅ SIMPLE COURSE SEARCH COMPLETED")
        print("="*60)
        
        return skill_courses

    def generate_structured_roadmap_with_resume(self, company: Dict, missing_skills: List[str], skill_courses: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Generate structured roadmap data for resume uploader"""
        print("=" * 60)
        print("🏗️  STARTING generate_structured_roadmap_with_resume (Simple)")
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
            "roadmapTitle": f"{company['company_name']} Internship Skill Development Roadmap",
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
        print("✅ COMPLETED generate_structured_roadmap_with_resume (Simple)")
        print("=" * 60)
        
        return structured_data

    def recommend_internship_with_resume(self, company_id: int, parsed_resume) -> str:
        """Generate internship recommendation using parsed resume data (Simple version)"""
        print("=" * 80)
        print("🚀 STARTING recommend_internship_with_resume (Simple)")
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
                return f"❌ Company with ID {company_id} not found"
            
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
                return f"""
-------------------------------------------------
Company: {company['company_name']}
Candidate: Resume Uploader

✅ Perfect Match! No missing skills found.
Your resume shows all required skills for this internship.
-------------------------------------------------
"""
            
            # Find courses for missing skills (using hardcoded links)
            print("📚 Finding courses for missing skills (Simple approach)...")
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
            print("✅ COMPLETED recommend_internship_with_resume (Simple)")
            print("=" * 80)
            return structured_data
            
        except Exception as e:
            print(f"❌ Error in recommend_internship_with_resume: {str(e)}")
            return f"❌ Error generating recommendation: {str(e)}"

    def recommend_internship(self, company_id: int, candidate_id: int) -> str:
        """Main method to generate internship recommendation (Simple version)"""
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
            
            # Find courses for missing skills (using hardcoded links)
            skill_courses = self.find_courses_for_missing_skills(missing_skills)
            
            # Generate structured roadmap
            structured_data = self.generate_structured_roadmap_with_resume(
                company,
                missing_skills,
                skill_courses
            )
            
            return structured_data
            
        except Exception as e:
            return f"❌ Error generating recommendation: {str(e)}"

def main():
    """Test the simple recommendation system"""
    recommender = SimpleRecommender()
    
    # Test with Google (ID: 1) and Priya Sharma (ID: 1)
    result = recommender.recommend_internship(1, 1)
    print(result)

if __name__ == "__main__":
    main()
