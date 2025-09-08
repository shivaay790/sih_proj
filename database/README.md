# Government Internship Recommendation System - Database

This folder contains synthetic data for the government internship recommendation system.

## Files

### `synthetic_data.json`
Complete dataset with companies, candidates, and internships in JSON format.

### `companies.json`
Extracted companies data only.

### `candidates.json`
Extracted candidates data only.

### `internships.json`
Extracted internships data only.

## Data Structure

### Companies (11 entries)
- **Tech Giants**: Google, Microsoft, Amazon, Apple, Meta
- **Streaming Services**: Netflix, Spotify
- **Transportation**: Tesla, Uber
- **Hospitality**: Airbnb
- **Social Media**: Twitter

Each company includes:
- Basic information (name, sector, industry)
- Core technologies
- Internship requirements
- Location and contact details

### Candidates (10 entries)
- **Gender Balance**: 5 Female, 5 Male
- **Experience Levels**: Mix of freshers (0 years) to experienced (3 years)
- **Skill Levels**: Beginner, Intermediate, Advanced across different technologies
- **Geographic Diversity**: Candidates from different Indian cities
- **Qualifications**: B.Tech, M.Tech, MBA combinations

### Internships (11 entries)
- **One internship per company**
- **Duration**: 8-16 weeks
- **Capacity**: 2-6 slots per internship
- **Skills Alignment**: Matches company requirements
- **Location Consistency**: Matches company locations

## Key Features

### Skill Overlap for Roadmap Generation
- Candidates have **partial skill overlap** with company requirements
- This creates **skill gaps** that can be addressed through roadmap generation
- Example: Google requires "Prolog Programming" and "OOPS" but most candidates lack these skills

### Geographic Distribution
- **Companies**: Bangalore (4), Mumbai (3), Delhi (2), Hyderabad (1), Pune (1), Gurgaon (1)
- **Candidates**: Distributed across major Indian cities
- **Location Preferences**: Candidates can specify preferred internship locations

### Realistic Skill Progression
- **Beginner**: Basic understanding, can work with guidance
- **Intermediate**: Can work independently on most tasks
- **Advanced**: Can lead projects and mentor others

### Professional References
- **Letters of Recommendation**: Mix of academic (Professors) and professional (Employers)
- **Institutions**: IITs, IIMs, VIT, and industry references

## Usage

### Loading Data in Backend
```python
import json

# Load complete dataset
with open('database/synthetic_data.json', 'r') as f:
    data = json.load(f)
    companies = data['companies']
    candidates = data['candidates']
    internships = data['internships']

# Load specific datasets
with open('database/companies.json', 'r') as f:
    companies = json.load(f)
```

### API Integration
The data can be integrated with the existing FastAPI backend to:
- Replace hardcoded company data
- Add candidate management endpoints
- Create internship matching algorithms
- Generate personalized roadmaps based on skill gaps

## Data Validation

### Consistency Checks
- ✅ All internships have corresponding companies
- ✅ Skill requirements match company core technologies
- ✅ Locations are consistent between companies and internships
- ✅ Candidate skills partially overlap with requirements (creating gaps)
- ✅ Gender balance maintained (50-50 split)
- ✅ Geographic diversity across India

### Skill Gap Examples
- **Google**: Requires "Prolog Programming" and "OOPS" - most candidates lack these
- **Microsoft**: Requires "Power BI" - some candidates have basic/intermediate level
- **Tesla**: Requires "Robotics" - most candidates have beginner level or none

This creates realistic scenarios for the roadmap generation system to recommend government courses for missing skills.
