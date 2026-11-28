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


# --- Experience-block parsing ------------------------------------------------
# PyPDF2 renders the Wingdings bullet of the generated resumes as U+007F.
BULLET_CHARS = "•‣▪●·∙⁃⁌◦*\x7f"
_BULLET_RE = re.compile(rf"^\s*[{re.escape(BULLET_CHARS)}]+\s*|^\s*[-–—]\s+")

_MONTH = (r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|"
          r"aug(?:ust)?|sep(?:t)?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?")
_DATE = rf"(?:(?:{_MONTH})\.?[ \t]*[,/'-]?[ \t]*\d{{2,4}}|\d{{1,2}}[/.]\d{{4}}|\d{{4}})"
_OPEN_END = r"present|current|currently|now|to\s*date|till\s*date|ongoing|date"

# Only [ \t] between the tokens, never \s: \s matches a newline and would
# splice the previous line's last word onto the year, which is what produced
# start_date='Corp\n2022'.
DATE_RANGE_RE = re.compile(
    rf"(?P<start>{_DATE})[ \t]*(?:[-–—]+|to|through|until|→)"
    rf"[ \t]*(?P<end>{_DATE}|{_OPEN_END})\b",
    re.IGNORECASE,
)

POSITION_SPLIT_RE = re.compile(
    r"[ \t]+[-–—|·•][ \t]+|[ \t]+\bat\b[ \t]+", re.IGNORECASE
)
_GENERIC_HEADER_RE = re.compile(r"[A-Z][A-Z&/ ]{2,34}")
_TERMINAL_PUNCT = ".!?;:"
HEADER_MAX_WORDS = 5
MAX_POSITION_WORDS = 14
HEADING_QUALIFIERS = {
    "work", "professional", "relevant", "employment", "history", "career",
    "summary", "technical", "academic", "additional", "other", "key", "core",
    "background", "details", "personal", "and", "&", "my", "me", "of",
}


def _strip_bullet(line: str) -> str:
    return _BULLET_RE.sub("", line, count=1).strip()


def _is_bullet(line: str) -> bool:
    return bool(_BULLET_RE.match(line))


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
        """Extract work experience from resume text.

        Resumes put the position on one line and the dates on the next, so this
        walks the experience section line by line instead of running a
        date-anchored regex over the whole block. Handling one line at a time is
        what makes it impossible for a date to absorb the previous line's text.
        """
        sections = self._split_into_sections(text)
        experience_section = self._find_section(sections, 'experience')
        if not experience_section:
            return []

        lines = [ln.strip() for ln in experience_section.split('\n') if ln.strip()]
        if lines and self._is_section_header(lines[0]):
            lines = lines[1:]

        entries: List[Dict[str, Any]] = []
        descriptions: List[List[str]] = []
        prev_line = ""

        def _new_entry(title: str = "", company: str = "") -> None:
            entries.append({
                'title': title, 'company': company,
                'start_date': "", 'end_date': "",
            })
            descriptions.append([])

        for line in lines:
            # A bullet always belongs to the entry above it.
            if _is_bullet(line):
                if not entries:
                    _new_entry()
                descriptions[-1].append(_strip_bullet(line))
                prev_line = line
                continue

            match = DATE_RANGE_RE.search(line)
            if match:
                head = line[:match.start()].strip(" \t|,·-–—")
                tail = line[match.end():].strip(" \t|,·-–—")
                if head and self._looks_like_position(head):
                    # "Data Analyst, Globex | 2019 - 2021"
                    _new_entry(*self._split_title_company(head))
                elif tail and self._looks_like_position(tail):
                    # "2019 - 2021  Data Analyst, Globex"
                    _new_entry(*self._split_title_company(tail))
                elif not entries or entries[-1]['start_date']:
                    _new_entry()
                entries[-1]['start_date'] = match.group('start').strip()
                entries[-1]['end_date'] = match.group('end').strip()
                prev_line = line
                continue

            # PyPDF2 hard-wraps long bullets. If the previous line did not end a
            # sentence, or this one starts lower-case, it is the rest of that bullet.
            wrapped = bool(prev_line) and prev_line.rstrip()[-1:] not in _TERMINAL_PUNCT
            if (entries and descriptions[-1]
                    and (wrapped or line[:1].islower())
                    and not POSITION_SPLIT_RE.search(line)):
                descriptions[-1][-1] = (descriptions[-1][-1] + " " + line).strip()
                prev_line = line
                continue

            if self._looks_like_position(line):
                _new_entry(*self._split_title_company(line))
            prev_line = line

        experiences: List[Dict[str, Any]] = []
        seen = set()
        for entry, desc in zip(entries, descriptions):
            # Drop prose that merely sat in the section with neither an employer
            # nor a date range.
            if not entry['start_date'] and not entry['company']:
                continue
            key = (entry['title'].lower(), entry['company'].lower(),
                   entry['start_date'].lower(), entry['end_date'].lower())
            if key in seen:
                continue
            seen.add(key)
            experiences.append({
                'title': entry['title'],
                'company': entry['company'],
                'start_date': entry['start_date'],
                'end_date': entry['end_date'],
                'duration': self._calculate_duration(
                    entry['start_date'], entry['end_date']),
                'description': "\n".join(desc).strip(),
            })
        return experiences

    def _split_title_company(self, line: str) -> tuple:
        """Split "Software Developer - Tech Corp" into its two halves."""
        parts = POSITION_SPLIT_RE.split(line, maxsplit=1)
        if len(parts) == 2:
            return (parts[0].strip(" ,–—-"),
                    parts[1].strip(" ,–—-"))
        parts = line.split(",", 1)
        if len(parts) == 2 and parts[1].strip():
            return parts[0].strip(), parts[1].strip(" ,.")
        return line.strip(), ""

    def _looks_like_position(self, line: str) -> bool:
        """True for a plausible "title - company" line, false for prose."""
        words = line.split()
        if len(words) < 2 or len(words) > MAX_POSITION_WORDS:
            return False
        return any(char.isalpha() for char in line)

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

    def _is_section_header(self, line: str) -> bool:
        """Is this line a section heading, rather than a line that merely
        mentions a section keyword ("... improved user experience")?"""
        probe = line.strip().rstrip(":").strip()
        if not probe or _is_bullet(line):
            return False
        if len(probe.split()) > HEADER_MAX_WORDS:
            return False
        if probe[-1] in _TERMINAL_PUNCT or DATE_RANGE_RE.search(probe):
            return False
        if not any(char.isalpha() for char in probe):
            return False

        looks_like_heading = probe.isupper() or line.strip().endswith(":")
        for pattern in self.section_patterns.values():
            match = re.search(pattern, probe)
            if not match:
                continue
            if looks_like_heading:
                return True
            # Mixed case: every word the keyword does not cover has to be a
            # heading qualifier ("Work Experience"), so a job title that merely
            # contains a keyword ("Technical Skills Trainer") is not a header.
            remainder = (probe[:match.start()] + " " + probe[match.end():]).split()
            if probe.istitle() and all(
                word.lower().strip(".,&") in HEADING_QUALIFIERS
                for word in remainder
            ):
                return True

        # An unlisted all-caps heading such as ACHIEVEMENTS still ends a section.
        return bool(_GENERIC_HEADER_RE.fullmatch(probe))

    def _split_into_sections(self, text: str) -> List[str]:
        """Split resume text into sections"""
        sections: List[str] = []
        current_section = ""

        for raw_line in text.split('\n'):
            line = raw_line.strip()
            if not line:
                continue
            if self._is_section_header(line) and current_section:
                sections.append(current_section.strip())
                current_section = line + "\n"
            else:
                current_section += line + "\n"

        if current_section:
            sections.append(current_section.strip())

        return sections

    def _find_section(self, sections: List[str], section_type: str) -> str:
        """Find a specific section by matching its HEADER line.

        Matching the body is what made the 'experience' lookup return the
        professional summary of any resume whose summary mentions experience.
        """
        pattern = self.section_patterns.get(section_type)
        if not pattern:
            return ""

        for section in sections:
            first_line = section.split('\n', 1)[0]
            if (self._is_section_header(first_line)
                    and re.search(pattern, first_line, re.IGNORECASE)):
                return section

        # No headings anywhere (plain-text resume): fall back to a body search.
        if not any(self._is_section_header(s.split('\n', 1)[0]) for s in sections):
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
