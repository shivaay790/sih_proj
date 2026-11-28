import re
import spacy
from typing import List, Dict, Any, Tuple
import json
from pathlib import Path

# Optional imports with fallbacks
try:
    from transformers import pipeline, AutoTokenizer, AutoModel
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("⚠️  Transformers not available. Using basic skill extraction.")

try:
    import numpy as np
    from sentence_transformers import SentenceTransformer
    from sklearn.metrics.pairwise import cosine_similarity
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("⚠️  Sentence transformers not available. Using basic similarity matching.")

class SkillExtractor:
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded for skill extraction")
        except OSError:
            print("⚠️  spaCy model not found. Using basic skill extraction.")
            self.nlp = None
        
        # Load BERT model for skill extraction
        self.skill_model = None
        self.skill_tokenizer = None
        
        # Try to load sentence transformer
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
                print("✅ Sentence transformer loaded")
            except Exception as e:
                print(f"⚠️  Sentence transformer not available: {e}")
                self.sentence_model = None
        else:
            self.sentence_model = None
        
        # Comprehensive skill database
        self.skill_database = self._load_skill_database()
        
        # Proficiency indicators
        self.proficiency_indicators = {
            'expert': ['expert', 'expertise', 'advanced', 'senior', 'lead', 'principal', 'architect'],
            'intermediate': ['intermediate', 'proficient', 'experienced', 'skilled', 'competent'],
            'beginner': ['beginner', 'basic', 'familiar', 'learning', 'entry-level', 'junior']
        }
        
        # Skill categories
        self.skill_categories = {
            'programming_languages': [
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'kotlin', 'swift',
                'php', 'ruby', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'bash', 'powershell'
            ],
            'frameworks': [
                'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails',
                'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'bootstrap', 'jquery'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb',
                'oracle', 'sqlite', 'mariadb', 'neo4j', 'influxdb'
            ],
            'cloud_platforms': [
                'aws', 'azure', 'google cloud', 'gcp', 'heroku', 'digitalocean', 'linode', 'vultr'
            ],
            'tools': [
                'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab', 'jira', 'confluence',
                'slack', 'trello', 'asana', 'figma', 'sketch', 'photoshop', 'illustrator'
            ],
            'methodologies': [
                'agile', 'scrum', 'kanban', 'devops', 'ci/cd', 'tdd', 'bdd', 'microservices',
                'rest api', 'graphql', 'soa', 'mvc', 'mvp'
            ]
        }

    def _load_skill_database(self) -> Dict[str, List[str]]:
        """Load comprehensive skill database"""
        return {
            'technical_skills': [
                # Programming Languages
                'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'go', 'rust', 'kotlin', 'swift',
                'php', 'ruby', 'scala', 'r', 'matlab', 'sql', 'html', 'css', 'bash', 'powershell',
                'perl', 'haskell', 'clojure', 'erlang', 'elixir', 'dart', 'lua', 'assembly',
                
                # Frameworks & Libraries
                'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails',
                'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'pandas', 'numpy', 'bootstrap', 'jquery',
                'node.js', 'next.js', 'nuxt.js', 'svelte', 'ember', 'backbone', 'meteor', 'fastapi',
                'hibernate', 'mybatis', 'jpa', 'struts', 'play', 'grails', 'symfony', 'codeigniter',
                
                # Databases
                'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb',
                'oracle', 'sqlite', 'mariadb', 'neo4j', 'influxdb', 'couchdb', 'riak', 'hbase',
                
                # Cloud Platforms
                'aws', 'azure', 'google cloud', 'gcp', 'heroku', 'digitalocean', 'linode', 'vultr',
                'ibm cloud', 'alibaba cloud', 'oracle cloud', 'salesforce', 'snowflake',
                
                # DevOps & Tools
                'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab', 'jira', 'confluence',
                'slack', 'trello', 'asana', 'figma', 'sketch', 'photoshop', 'illustrator',
                'terraform', 'ansible', 'chef', 'puppet', 'vagrant', 'prometheus', 'grafana',
                'elk stack', 'splunk', 'new relic', 'datadog', 'sentry', 'rollbar',
                
                # Methodologies
                'agile', 'scrum', 'kanban', 'devops', 'ci/cd', 'tdd', 'bdd', 'microservices',
                'rest api', 'graphql', 'soa', 'mvc', 'mvp', 'lean', 'six sigma', 'itil',
                
                # Specialized Skills
                'machine learning', 'deep learning', 'artificial intelligence', 'data science',
                'computer vision', 'natural language processing', 'nlp', 'blockchain', 'cryptocurrency',
                'cybersecurity', 'penetration testing', 'ethical hacking', 'forensics',
                'mobile development', 'ios', 'android', 'react native', 'flutter', 'xamarin',
                'game development', 'unity', 'unreal engine', 'webgl', 'opengl',
                'embedded systems', 'iot', 'arduino', 'raspberry pi', 'fpga', 'verilog'
            ],
            'soft_skills': [
                'leadership', 'communication', 'teamwork', 'problem solving', 'critical thinking',
                'time management', 'project management', 'mentoring', 'collaboration', 'adaptability',
                'creativity', 'analytical thinking', 'decision making', 'negotiation', 'presentation',
                'public speaking', 'writing', 'research', 'attention to detail', 'multitasking',
                'customer service', 'sales', 'marketing', 'business development', 'strategic planning'
            ],
            'languages': [
                'english', 'spanish', 'french', 'german', 'italian', 'portuguese', 'chinese',
                'japanese', 'korean', 'arabic', 'hindi', 'russian', 'dutch', 'swedish', 'norwegian'
            ]
        }

    def extract_skills(self, text: str) -> List[Dict[str, Any]]:
        """Extract skills from resume text with proficiency levels"""
        skills = []
        
        # Combine all skills from database
        all_skills = []
        for category, skill_list in self.skill_database.items():
            all_skills.extend(skill_list)
        
        # Extract skills using multiple methods
        extracted_skills = set()
        
        # Method 1: Direct keyword matching
        direct_skills = self._extract_direct_skills(text, all_skills)
        extracted_skills.update(direct_skills)
        
        # Method 2: Context-aware extraction using spaCy
        if self.nlp:
            context_skills = self._extract_context_skills(text)
            extracted_skills.update(context_skills)
        
        # Method 3: Pattern-based extraction
        pattern_skills = self._extract_pattern_skills(text)
        extracted_skills.update(pattern_skills)
        
        # Process each extracted skill
        for skill in extracted_skills:
            skill_info = self._analyze_skill(text, skill)
            if skill_info:
                skills.append(skill_info)
        
        # Sort by relevance and proficiency
        skills.sort(key=lambda x: (x['proficiency_score'], x['relevance_score']), reverse=True)
        
        return skills[:50]  # Return top 50 skills

    @staticmethod
    def _mentions(text_lower: str, term: str) -> bool:
        """Whole-word test for a skill term.

        A plain ``term in text`` check matched single-letter skills inside
        unrelated words, so 'r' was reported from any resume containing the
        letter and 'sql' from the word 'postgresql'. Word boundaries are
        applied with lookarounds rather than \\b because \\b does not behave
        as wanted next to the punctuation in names like 'c++' and 'c#'.
        """
        if not term:
            return False
        prefix = r"(?<!\w)" if term[0].isalnum() else ""
        suffix = r"(?!\w)" if term[-1].isalnum() else ""
        return re.search(prefix + re.escape(term) + suffix, text_lower) is not None

    def _extract_direct_skills(self, text: str, skill_list: List[str]) -> set:
        """Extract skills using direct keyword matching"""
        found_skills = set()
        text_lower = text.lower()

        for skill in skill_list:
            # Exact match
            if self._mentions(text_lower, skill.lower()):
                found_skills.add(skill)
                continue

            # Fuzzy matching for variations
            variations = self._get_skill_variations(skill)
            for variation in variations:
                if self._mentions(text_lower, variation.lower()):
                    found_skills.add(skill)
                    break

        return found_skills

    def _extract_context_skills(self, text: str) -> set:
        """Extract skills using spaCy NER and context analysis"""
        if not self.nlp:
            return set()
        
        found_skills = set()
        doc = self.nlp(text)
        
        # Look for skills in specific contexts
        skill_contexts = [
            'skills', 'technologies', 'tools', 'languages', 'frameworks',
            'experience with', 'proficient in', 'familiar with', 'expert in'
        ]
        
        for sent in doc.sents:
            sent_text = sent.text.lower()

            # Check if sentence contains skill context
            if not any(context in sent_text for context in skill_contexts):
                continue

            # Match each known skill against the whole sentence as a complete
            # phrase. The previous version compared single tokens against
            # skill names in BOTH directions, which produced two classes of
            # false positive: a short skill contained in a longer word ('r'
            # from 'docker', 'sql' from 'postgresql'), and any longer skill
            # merely containing the token ('react' pulled in 'react native',
            # 'learning' pulled in 'deep learning', 'service' pulled in
            # 'microservices') even when the rest of the phrase was absent.
            for skill in self.skill_database['technical_skills']:
                if self._mentions(sent_text, skill.lower()):
                    found_skills.add(skill)

        return found_skills

    def _extract_pattern_skills(self, text: str) -> set:
        """Extract skills using regex patterns"""
        found_skills = set()
        
        # Common skill patterns
        patterns = [
            r'(?i)(?:proficient|experienced|skilled|expert)\s+(?:in|with)\s+([^,\n]+)',
            r'(?i)(?:knowledge|experience)\s+(?:of|in)\s+([^,\n]+)',
            r'(?i)(?:familiar|comfortable)\s+(?:with|in)\s+([^,\n]+)',
            r'(?i)(?:technologies?|tools?|languages?|frameworks?):\s*([^,\n]+)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text)
            for match in matches:
                skill_text = match.group(1).strip()
                
                # Split by common delimiters
                skills = re.split(r'[,;|&]', skill_text)
                for skill in skills:
                    skill = skill.strip().lower()
                    if len(skill) > 2:
                        # Check if it's a known skill. The phrase must contain
                        # the known skill as whole words: the previous
                        # bidirectional substring test let any short skill match
                        # a phrase that merely contained its letters, so 'r' was
                        # reported from phrases like 'proficient in Python'.
                        for known_skill in self.skill_database['technical_skills']:
                            if self._mentions(skill, known_skill.lower()):
                                found_skills.add(known_skill)

        return found_skills

    def _analyze_skill(self, text: str, skill: str) -> Dict[str, Any]:
        """Analyze individual skill for proficiency and relevance"""
        skill_lower = skill.lower()
        text_lower = text.lower()
        
        # Find skill mentions in text
        mentions = []
        for match in re.finditer(re.escape(skill_lower), text_lower):
            start = max(0, match.start() - 100)
            end = min(len(text), match.end() + 100)
            context = text[start:end]
            mentions.append(context)
        
        if not mentions:
            return None
        
        # Determine proficiency level
        proficiency = self._determine_proficiency(text_lower, skill_lower)
        proficiency_score = self._calculate_proficiency_score(proficiency)
        
        # Calculate relevance score
        relevance_score = self._calculate_relevance_score(mentions, skill)
        
        # Determine category
        category = self._categorize_skill(skill)
        
        # Extract years of experience if mentioned
        years_experience = self._extract_years_experience(text_lower, skill_lower)
        
        return {
            'skill': skill,
            'category': category,
            'proficiency': proficiency,
            'proficiency_score': proficiency_score,
            'relevance_score': relevance_score,
            'years_experience': years_experience,
            'mentions': len(mentions),
            'context': mentions[0] if mentions else ""
        }

    def _determine_proficiency(self, text: str, skill: str) -> str:
        """Determine proficiency level for a skill"""
        # Find context around skill mentions
        skill_contexts = []
        for match in re.finditer(re.escape(skill), text):
            start = max(0, match.start() - 50)
            end = min(len(text), match.end() + 50)
            context = text[start:end].lower()
            skill_contexts.append(context)
        
        # Check for proficiency indicators
        expert_count = sum(1 for context in skill_contexts 
                          if any(indicator in context for indicator in self.proficiency_indicators['expert']))
        intermediate_count = sum(1 for context in skill_contexts 
                               if any(indicator in context for indicator in self.proficiency_indicators['intermediate']))
        beginner_count = sum(1 for context in skill_contexts 
                           if any(indicator in context for indicator in self.proficiency_indicators['beginner']))
        
        # Determine proficiency based on indicators
        if expert_count > intermediate_count and expert_count > beginner_count:
            return 'expert'
        elif intermediate_count > beginner_count:
            return 'intermediate'
        elif beginner_count > 0:
            return 'beginner'
        else:
            # Default based on years of experience
            years = self._extract_years_experience(text, skill)
            if years >= 5:
                return 'expert'
            elif years >= 2:
                return 'intermediate'
            else:
                return 'beginner'

    def _calculate_proficiency_score(self, proficiency: str) -> float:
        """Calculate numerical proficiency score"""
        scores = {
            'expert': 0.9,
            'intermediate': 0.6,
            'beginner': 0.3
        }
        return scores.get(proficiency, 0.3)

    def _calculate_relevance_score(self, mentions: List[str], skill: str) -> float:
        """Calculate relevance score based on mentions and context"""
        if not mentions:
            return 0.0
        
        # Base score from number of mentions
        base_score = min(len(mentions) * 0.1, 0.5)
        
        # Boost score for skills in important sections
        important_sections = ['experience', 'skills', 'summary', 'objective']
        section_boost = 0.0
        
        for mention in mentions:
            mention_lower = mention.lower()
            if any(section in mention_lower for section in important_sections):
                section_boost += 0.1
        
        return min(base_score + section_boost, 1.0)

    def _categorize_skill(self, skill: str) -> str:
        """Categorize skill into predefined categories"""
        skill_lower = skill.lower()
        
        for category, skills in self.skill_categories.items():
            if any(s in skill_lower for s in skills):
                return category
        
        # Check soft skills
        if skill_lower in self.skill_database['soft_skills']:
            return 'soft_skills'
        
        # Check languages
        if skill_lower in self.skill_database['languages']:
            return 'languages'
        
        return 'other'

    def _extract_years_experience(self, text: str, skill: str) -> float:
        """Extract years of experience for a specific skill"""
        # Look for patterns like "5 years of Python" or "Python (3 years)"
        patterns = [
            rf'(\d+(?:\.\d+)?)\s*years?\s*(?:of\s*)?{re.escape(skill)}',
            rf'{re.escape(skill)}\s*\((\d+(?:\.\d+)?)\s*years?\)',
            rf'{re.escape(skill)}\s*(\d+(?:\.\d+)?)\s*years?',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    years = float(match.group(1))
                    return years
                except ValueError:
                    continue
        
        return 0.0

    def _get_skill_variations(self, skill: str) -> List[str]:
        """Get common variations of a skill name"""
        variations = [skill]
        
        # Common variations
        if skill.lower() == 'javascript':
            variations.extend(['js', 'ecmascript', 'node.js', 'nodejs'])
        elif skill.lower() == 'c++':
            variations.extend(['cpp', 'c plus plus'])
        elif skill.lower() == 'c#':
            variations.extend(['csharp', 'c sharp'])
        elif skill.lower() == 'machine learning':
            variations.extend(['ml', 'machine learning', 'ai'])
        elif skill.lower() == 'artificial intelligence':
            variations.extend(['ai', 'machine intelligence'])
        
        return variations
