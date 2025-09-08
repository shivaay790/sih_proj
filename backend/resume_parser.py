import PyPDF2
import docx
import re
import spacy
from typing import Dict, List, Any
from pathlib import Path
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
import dateutil.parser as date_parser
from datetime import datetime

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class ResumeParser:
    def __init__(self):
        # Load spaCy model for NER
        try:
            self.nlp = spacy.load("en_core_web_sm")
            print("✅ spaCy model loaded successfully")
        except OSError:
            print("⚠️  spaCy model not found. Running in basic mode.")
            print("   For full features, install: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        self.stop_words = set(stopwords.words('english'))
        
        # Common patterns for resume sections
        self.section_patterns = {
            'experience': r'(?i)(experience|work\s+history|employment|professional\s+experience)',
            'education': r'(?i)(education|academic|qualification|degree)',
            'skills': r'(?i)(skills|technical\s+skills|competencies|expertise)',
            'certifications': r'(?i)(certification|certificate|license|credential)',
            'projects': r'(?i)(projects|portfolio|work\s+samples)',
            'summary': r'(?i)(summary|objective|profile|about)'
        }
        
        # Education level keywords
        self.education_levels = {
            'high_school': ['high school', 'secondary school', 'diploma'],
            'associate': ['associate', 'a.a.', 'a.s.', 'aas'],
            'bachelor': ['bachelor', 'b.a.', 'b.s.', 'b.tech', 'b.e.', 'bachelor of'],
            'master': ['master', 'm.a.', 'm.s.', 'm.tech', 'm.e.', 'master of', 'mba'],
            'phd': ['phd', 'ph.d', 'doctorate', 'doctoral', 'd.phil']
        }

    def parse_file(self, file_path: str) -> Dict[str, str]:
        """Parse resume file and extract text"""
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self._parse_pdf(file_path)
        elif file_path.suffix.lower() in ['.docx', '.doc']:
            return self._parse_docx(file_path)
        elif file_path.suffix.lower() == '.txt':
            return self._parse_txt(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")

    def _parse_pdf(self, file_path: Path) -> Dict[str, str]:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Error reading PDF: {str(e)}")
        
        return {"text": text.strip()}

    def _parse_docx(self, file_path: Path) -> Dict[str, str]:
        """Extract text from DOCX file"""
        try:
            doc = docx.Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            raise ValueError(f"Error reading DOCX: {str(e)}")
        
        return {"text": text.strip()}

    def _parse_txt(self, file_path: Path) -> Dict[str, str]:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
        except Exception as e:
            raise ValueError(f"Error reading TXT: {str(e)}")
        
        return {"text": text.strip()}

    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience from resume text"""
        experiences = []
        
        # Split text into sections
        sections = self._split_into_sections(text)
        experience_section = self._find_section(sections, 'experience')
        
        if not experience_section:
            return experiences
        
        # Extract experience entries
        experience_patterns = [
            r'(?i)(\w+\s+\d{4})\s*[-–—]\s*(\w+\s+\d{4}|\w+)\s*(.*?)(?=\w+\s+\d{4}|$)',
            r'(?i)(\d{4})\s*[-–—]\s*(\d{4}|\w+)\s*(.*?)(?=\d{4}|$)',
        ]
        
        for pattern in experience_patterns:
            matches = re.finditer(pattern, experience_section, re.DOTALL)
            for match in matches:
                start_date = match.group(1).strip()
                end_date = match.group(2).strip()
                description = match.group(3).strip()
                
                # Extract job title and company
                lines = description.split('\n')
                job_title = lines[0].strip() if lines else ""
                company = lines[1].strip() if len(lines) > 1 else ""
                
                # Calculate duration
                duration = self._calculate_duration(start_date, end_date)
                
                experiences.append({
                    'title': job_title,
                    'company': company,
                    'start_date': start_date,
                    'end_date': end_date,
                    'duration': duration,
                    'description': description
                })
        
        return experiences

    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information from resume text"""
        education = []
        
        sections = self._split_into_sections(text)
        education_section = self._find_section(sections, 'education')
        
        if not education_section:
            return education
        
        # Education patterns
        education_patterns = [
            r'(?i)(bachelor|master|phd|associate|diploma|degree).*?(\d{4})',
            r'(?i)(university|college|institute).*?(\d{4})',
        ]
        
        for pattern in education_patterns:
            matches = re.finditer(pattern, education_section, re.DOTALL)
            for match in matches:
                degree_info = match.group(0).strip()
                year = match.group(2) if len(match.groups()) > 1 else ""
                
                # Determine education level
                level = self._determine_education_level(degree_info)
                
                education.append({
                    'degree': degree_info,
                    'year': year,
                    'level': level,
                    'institution': self._extract_institution(degree_info)
                })
        
        return education

    def extract_certifications(self, text: str) -> List[Dict[str, Any]]:
        """Extract certifications from resume text"""
        certifications = []
        
        sections = self._split_into_sections(text)
        cert_section = self._find_section(sections, 'certifications')
        
        if not cert_section:
            # Look for certifications in skills section
            skills_section = self._find_section(sections, 'skills')
            if skills_section:
                cert_section = skills_section
        
        if cert_section:
            # Common certification patterns
            cert_patterns = [
                r'(?i)(aws|azure|gcp|pmp|cissp|cisa|cism|comptia|cisco|microsoft|google|salesforce).*?(certified|certification|certificate)',
                r'(?i)(certified|certificate|certification).*?(aws|azure|gcp|pmp|cissp|cisa|cism|comptia|cisco|microsoft|google|salesforce)',
            ]
            
            for pattern in cert_patterns:
                matches = re.finditer(pattern, cert_section, re.IGNORECASE)
                for match in matches:
                    cert_name = match.group(0).strip()
                    certifications.append({
                        'name': cert_name,
                        'issuer': self._extract_cert_issuer(cert_name),
                        'type': self._categorize_certification(cert_name)
                    })
        
        return certifications

    def calculate_experience_years(self, experiences: List[Dict[str, Any]]) -> float:
        """Calculate total years of experience"""
        total_months = 0
        
        for exp in experiences:
            if exp.get('duration'):
                # Parse duration string (e.g., "2 years 3 months")
                duration = exp['duration'].lower()
                years_match = re.search(r'(\d+)\s*year', duration)
                months_match = re.search(r'(\d+)\s*month', duration)
                
                years = int(years_match.group(1)) if years_match else 0
                months = int(months_match.group(1)) if months_match else 0
                
                total_months += years * 12 + months
        
        return round(total_months / 12, 1)

    def _split_into_sections(self, text: str) -> List[str]:
        """Split resume text into sections"""
        sections = []
        current_section = ""
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if line is a section header
            is_header = any(re.search(pattern, line) for pattern in self.section_patterns.values())
            
            if is_header and current_section:
                sections.append(current_section.strip())
                current_section = line + "\n"
            else:
                current_section += line + "\n"
        
        if current_section:
            sections.append(current_section.strip())
        
        return sections

    def _find_section(self, sections: List[str], section_type: str) -> str:
        """Find specific section in resume"""
        pattern = self.section_patterns.get(section_type)
        if not pattern:
            return ""
        
        for section in sections:
            if re.search(pattern, section, re.IGNORECASE):
                return section
        
        return ""

    def _calculate_duration(self, start_date: str, end_date: str) -> str:
        """Calculate duration between dates"""
        try:
            # Parse dates
            start = date_parser.parse(start_date, fuzzy=True)
            
            if end_date.lower() in ['present', 'current', 'now']:
                end = datetime.now()
            else:
                end = date_parser.parse(end_date, fuzzy=True)
            
            # Calculate difference
            delta = end - start
            years = delta.days // 365
            months = (delta.days % 365) // 30
            
            if years > 0 and months > 0:
                return f"{years} years {months} months"
            elif years > 0:
                return f"{years} years"
            else:
                return f"{months} months"
                
        except:
            return "Unknown"

    def _determine_education_level(self, degree_text: str) -> str:
        """Determine education level from degree text"""
        degree_lower = degree_text.lower()
        
        for level, keywords in self.education_levels.items():
            if any(keyword in degree_lower for keyword in keywords):
                return level
        
        return "unknown"

    def _extract_institution(self, degree_text: str) -> str:
        """Extract institution name from degree text"""
        # Simple extraction - look for common institution indicators
        institution_patterns = [
            r'(?i)(university|college|institute|school)\s+of\s+([^,\n]+)',
            r'(?i)([^,\n]*(?:university|college|institute)[^,\n]*)',
        ]
        
        for pattern in institution_patterns:
            match = re.search(pattern, degree_text)
            if match:
                return match.group(0).strip()
        
        return "Unknown"

    def _extract_cert_issuer(self, cert_name: str) -> str:
        """Extract certification issuer"""
        cert_lower = cert_name.lower()
        
        issuers = {
            'aws': 'Amazon Web Services',
            'azure': 'Microsoft',
            'gcp': 'Google Cloud Platform',
            'pmp': 'Project Management Institute',
            'cissp': 'ISC2',
            'cisa': 'ISACA',
            'cism': 'ISACA',
            'comptia': 'CompTIA',
            'cisco': 'Cisco',
            'microsoft': 'Microsoft',
            'google': 'Google',
            'salesforce': 'Salesforce'
        }
        
        for key, issuer in issuers.items():
            if key in cert_lower:
                return issuer
        
        return "Unknown"

    def _categorize_certification(self, cert_name: str) -> str:
        """Categorize certification type"""
        cert_lower = cert_name.lower()
        
        if any(cloud in cert_lower for cloud in ['aws', 'azure', 'gcp', 'cloud']):
            return 'Cloud Computing'
        elif any(sec in cert_lower for sec in ['security', 'cissp', 'cisa', 'cism']):
            return 'Security'
        elif any(proj in cert_lower for proj in ['pmp', 'project', 'management']):
            return 'Project Management'
        elif any(net in cert_lower for net in ['network', 'cisco', 'ccna']):
            return 'Networking'
        else:
            return 'Other'
