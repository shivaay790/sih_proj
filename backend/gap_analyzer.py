from typing import List, Dict, Any
from fuzzywuzzy import fuzz
import re

# Optional imports with fallbacks
try:
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️  Sentence transformers not available. Using basic similarity matching.")

class GapAnalyzer:
    def __init__(self):
        # Load sentence transformer for semantic similarity
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"⚠️  Sentence transformer not available: {e}")
                self.sentence_model = None
        else:
            self.sentence_model = None
        
        # Skill importance weights
        self.skill_weights = {
            'required': 1.0,
            'preferred': 0.7,
            'nice_to_have': 0.3
        }
        
        # Experience level mapping
        self.experience_levels = {
            'entry': (0, 2),
            'junior': (1, 3),
            'mid': (2, 5),
            'senior': (4, 8),
            'lead': (6, 12),
            'principal': (8, 15),
            'architect': (10, 20)
        }
        
        # Education level hierarchy
        self.education_hierarchy = {
            'high_school': 1,
            'associate': 2,
            'bachelor': 3,
            'master': 4,
            'phd': 5
        }

    def analyze_gaps(self, parsed_resume: Any, job_requirements: Any) -> Dict[str, Any]:
        """Analyze gaps between candidate profile and job requirements"""
        
        # Extract candidate skills
        candidate_skills = [skill['skill'].lower() for skill in parsed_resume.skills]
        candidate_skill_details = {skill['skill'].lower(): skill for skill in parsed_resume.skills}
        
        # Analyze skill gaps
        skill_gaps = self._analyze_skill_gaps(
            candidate_skills, 
            job_requirements.required_skills + job_requirements.preferred_skills,
            job_requirements.required_skills
        )
        
        # Analyze missing skills
        missing_skills = self._find_missing_skills(
            candidate_skills,
            job_requirements.required_skills,
            job_requirements.preferred_skills
        )
        
        # Analyze experience gap
        candidate_experience = parsed_resume.summary.get('years_experience', 0)
        experience_gap = self._analyze_experience_gap(
            candidate_experience,
            job_requirements.experience_years
        )
        
        # Analyze education gap
        candidate_education = parsed_resume.summary.get('education_level', 'unknown')
        education_gap = self._analyze_education_gap(
            candidate_education,
            job_requirements.education_level
        )
        
        # Analyze missing certifications
        candidate_certs = [cert['name'].lower() for cert in parsed_resume.certifications]
        missing_certifications = self._find_missing_certifications(
            candidate_certs,
            job_requirements.certifications
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            missing_skills,
            skill_gaps,
            experience_gap,
            education_gap,
            missing_certifications,
            candidate_skill_details
        )
        
        # Calculate overall match score
        match_score = self._calculate_match_score(
            skill_gaps,
            experience_gap,
            education_gap,
            missing_certifications,
            len(job_requirements.required_skills),
            len(job_requirements.preferred_skills)
        )
        
        return {
            'missing_skills': missing_skills,
            'skill_gaps': skill_gaps,
            'experience_gap': experience_gap,
            'education_gap': education_gap,
            'missing_certifications': missing_certifications,
            'recommendations': recommendations,
            'match_score': match_score
        }

    def _analyze_skill_gaps(self, candidate_skills: List[str], 
                          job_skills: List[str], required_skills: List[str]) -> List[Dict[str, Any]]:
        """Analyze gaps in candidate skills"""
        gaps = []
        
        for job_skill in job_skills:
            job_skill_lower = job_skill.lower()
            
            # Check for exact match
            if job_skill_lower in candidate_skills:
                gaps.append({
                    'skill': job_skill,
                    'status': 'present',
                    'match_type': 'exact',
                    'similarity': 1.0,
                    'is_required': job_skill_lower in [s.lower() for s in required_skills]
                })
                continue
            
            # Check for fuzzy match
            best_match = None
            best_similarity = 0
            
            for candidate_skill in candidate_skills:
                # Fuzzy string matching
                fuzzy_score = fuzz.ratio(job_skill_lower, candidate_skill) / 100.0
                
                # Semantic similarity using sentence transformers
                semantic_similarity = self._calculate_semantic_similarity(job_skill, candidate_skill)
                
                # Combined similarity score
                combined_similarity = (fuzzy_score * 0.3) + (semantic_similarity * 0.7)
                
                if combined_similarity > best_similarity and combined_similarity > 0.6:
                    best_similarity = combined_similarity
                    best_match = candidate_skill
            
            if best_match:
                gaps.append({
                    'skill': job_skill,
                    'status': 'partial',
                    'match_type': 'similar',
                    'similarity': best_similarity,
                    'matched_skill': best_match,
                    'is_required': job_skill_lower in [s.lower() for s in required_skills]
                })
            else:
                gaps.append({
                    'skill': job_skill,
                    'status': 'missing',
                    'match_type': 'none',
                    'similarity': 0.0,
                    'is_required': job_skill_lower in [s.lower() for s in required_skills]
                })
        
        return gaps

    def _find_missing_skills(self, candidate_skills: List[str], 
                           required_skills: List[str], preferred_skills: List[str]) -> List[str]:
        """Find skills that are completely missing"""
        missing = []
        
        all_job_skills = [skill.lower() for skill in required_skills + preferred_skills]
        
        for job_skill in all_job_skills:
            # Check for exact match
            if job_skill in candidate_skills:
                continue
            
            # Check for similar skills
            has_similar = False
            for candidate_skill in candidate_skills:
                if self._are_skills_similar(job_skill, candidate_skill):
                    has_similar = True
                    break
            
            if not has_similar:
                missing.append(job_skill)
        
        return missing

    def _analyze_experience_gap(self, candidate_years: float, required_years: int) -> Dict[str, Any]:
        """Analyze experience gap"""
        gap = required_years - candidate_years
        
        if gap <= 0:
            return {
                'gap_years': 0,
                'status': 'sufficient',
                'message': f'Candidate has {candidate_years} years, meets requirement of {required_years} years'
            }
        elif gap <= 1:
            return {
                'gap_years': gap,
                'status': 'minor',
                'message': f'Candidate has {candidate_years} years, slightly below requirement of {required_years} years'
            }
        elif gap <= 3:
            return {
                'gap_years': gap,
                'status': 'moderate',
                'message': f'Candidate has {candidate_years} years, moderately below requirement of {required_years} years'
            }
        else:
            return {
                'gap_years': gap,
                'status': 'significant',
                'message': f'Candidate has {candidate_years} years, significantly below requirement of {required_years} years'
            }

    def _analyze_education_gap(self, candidate_education: str, required_education: str) -> Dict[str, Any]:
        """Analyze education gap"""
        candidate_level = self.education_hierarchy.get(candidate_education, 0)
        required_level = self.education_hierarchy.get(required_education.lower(), 0)
        
        if candidate_level >= required_level:
            return {
                'status': 'sufficient',
                'message': f'Candidate has {candidate_education} education, meets requirement of {required_education}'
            }
        else:
            gap = required_level - candidate_level
            return {
                'status': 'insufficient',
                'gap_levels': gap,
                'message': f'Candidate has {candidate_education} education, below requirement of {required_education}'
            }

    def _find_missing_certifications(self, candidate_certs: List[str], 
                                   required_certs: List[str]) -> List[str]:
        """Find missing certifications"""
        missing = []
        required_certs_lower = [cert.lower() for cert in required_certs]
        
        for required_cert in required_certs_lower:
            has_cert = False
            
            for candidate_cert in candidate_certs:
                if self._are_certifications_similar(required_cert, candidate_cert):
                    has_cert = True
                    break
            
            if not has_cert:
                missing.append(required_cert)
        
        return missing

    def _generate_recommendations(self, missing_skills: List[str], 
                                skill_gaps: List[Dict[str, Any]],
                                experience_gap: Dict[str, Any],
                                education_gap: Dict[str, Any],
                                missing_certifications: List[str],
                                candidate_skill_details: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Skill-based recommendations
        critical_missing = [gap for gap in skill_gaps if gap['is_required'] and gap['status'] == 'missing']
        if critical_missing:
            recommendations.append(f"Focus on learning these critical skills: {', '.join([gap['skill'] for gap in critical_missing[:3]])}")
        
        # Experience recommendations
        if experience_gap['status'] in ['moderate', 'significant']:
            recommendations.append(f"Gain {experience_gap['gap_years']} more years of experience through internships, freelance work, or side projects")
        
        # Education recommendations
        if education_gap['status'] == 'insufficient':
            recommendations.append(f"Consider pursuing {education_gap['gap_levels']} additional education level(s) or equivalent certifications")
        
        # Certification recommendations
        if missing_certifications:
            recommendations.append(f"Obtain these certifications: {', '.join(missing_certifications[:3])}")
        
        # Skill improvement recommendations
        partial_skills = [gap for gap in skill_gaps if gap['status'] == 'partial']
        if partial_skills:
            recommendations.append(f"Improve proficiency in: {', '.join([gap['skill'] for gap in partial_skills[:3]])}")
        
        # General recommendations
        if len(missing_skills) > 5:
            recommendations.append("Consider taking online courses or bootcamps to quickly acquire multiple missing skills")
        
        if not recommendations:
            recommendations.append("Profile looks strong! Consider highlighting your unique strengths and achievements")
        
        return recommendations

    def _calculate_match_score(self, skill_gaps: List[Dict[str, Any]],
                             experience_gap: Dict[str, Any],
                             education_gap: Dict[str, Any],
                             missing_certifications: List[str],
                             num_required_skills: int,
                             num_preferred_skills: int) -> float:
        """Calculate overall match score (0-100)"""
        
        # Skill score (60% weight)
        skill_score = 0
        if skill_gaps:
            present_skills = sum(1 for gap in skill_gaps if gap['status'] == 'present')
            partial_skills = sum(1 for gap in skill_gaps if gap['status'] == 'partial')
            total_skills = len(skill_gaps)
            
            skill_score = ((present_skills * 1.0) + (partial_skills * 0.5)) / total_skills
        
        # Experience score (20% weight)
        experience_score = 1.0
        if experience_gap['status'] == 'sufficient':
            experience_score = 1.0
        elif experience_gap['status'] == 'minor':
            experience_score = 0.8
        elif experience_gap['status'] == 'moderate':
            experience_score = 0.6
        else:
            experience_score = 0.3
        
        # Education score (10% weight)
        education_score = 1.0 if education_gap['status'] == 'sufficient' else 0.5
        
        # Certification score (10% weight)
        cert_score = 1.0
        if missing_certifications:
            cert_score = max(0.3, 1.0 - (len(missing_certifications) * 0.2))
        
        # Calculate weighted average
        overall_score = (
            skill_score * 0.6 +
            experience_score * 0.2 +
            education_score * 0.1 +
            cert_score * 0.1
        )
        
        return round(overall_score * 100, 1)

    def _calculate_semantic_similarity(self, skill1: str, skill2: str) -> float:
        """Calculate semantic similarity between two skills"""
        if not self.sentence_model:
            return 0.0
        
        try:
            embeddings = self.sentence_model.encode([skill1, skill2])
            similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
            return float(similarity)
        except:
            return 0.0

    def _are_skills_similar(self, skill1: str, skill2: str, threshold: float = 0.7) -> bool:
        """Check if two skills are similar"""
        # Fuzzy matching
        fuzzy_score = fuzz.ratio(skill1, skill2) / 100.0
        
        # Semantic similarity
        semantic_score = self._calculate_semantic_similarity(skill1, skill2)
        
        # Combined score
        combined_score = (fuzzy_score * 0.3) + (semantic_score * 0.7)
        
        return combined_score >= threshold

    def _are_certifications_similar(self, cert1: str, cert2: str, threshold: float = 0.8) -> bool:
        """Check if two certifications are similar"""
        # Extract key terms from certification names
        cert1_terms = set(re.findall(r'\b\w+\b', cert1.lower()))
        cert2_terms = set(re.findall(r'\b\w+\b', cert2.lower()))
        
        # Calculate Jaccard similarity
        intersection = len(cert1_terms.intersection(cert2_terms))
        union = len(cert1_terms.union(cert2_terms))
        
        if union == 0:
            return False
        
        jaccard_similarity = intersection / union
        return jaccard_similarity >= threshold
