# Internship Recommendation Assistant

An AI-powered system that compares candidate skills with company requirements and generates personalized roadmaps using government course portals.

## Features

### 🎯 **Skill Gap Analysis**
- Compares candidate skills with company internship requirements
- Identifies missing skills that need to be developed
- Calculates match percentage between candidate and company

### 🕷️ **Government Portal Integration**
- Searches 4 major government education portals:
  - [BharatSkills](https://bharatskills.gov.in/) - Skill development platform
  - [Skill India Digital](https://www.skillindiadigital.gov.in/courses) - Skill development platform
  - [SWAYAM](https://swayam.gov.in/explorer) - Ministry of Education initiative
  - [NDLI](https://www.ndl.gov.in/he_search) - National Digital Library of India
- Uses Selenium WebDriver for automated course discovery
- Targets specific CSS selectors for each portal:
  - BharatSkills, SkillIndiaDigital, Swayam: `.mat-mdc-form-field-infix` search box, `.col-xl-4.col-lg-6.col-md-6.col-12` course cards
  - NDLI: `.form-control.dropdown-toggle.input-search` search box, first anchor tag results
- Always takes the first result for each skill
- Returns "NA" if no results found
- Falls back to hardcoded course data when scraping fails

### 📋 **Personalized Roadmaps**
- Generates detailed recommendation reports
- Provides course links, durations, and providers
- Creates timeline suggestions for skill development
- Downloads reports as text files

## API Endpoints

### Database Access
- `GET /database/companies` - Get all companies
- `GET /database/candidates` - Get all candidates  
- `GET /database/internships` - Get all internships

### Recommendation System
- `POST /recommend-internship?company_id={id}&candidate_id={id}` - Generate full recommendation
- `POST /analyze-skill-gaps?company_id={id}&candidate_id={id}` - Analyze skill gaps only

## Usage Examples

### Generate Full Recommendation
```bash
curl -X POST "http://localhost:8000/recommend-internship?company_id=1&candidate_id=1"
```

### Analyze Skill Gaps
```bash
curl -X POST "http://localhost:8000/analyze-skill-gaps?company_id=1&candidate_id=1"
```

## Output Format

The system generates reports in the following template:

```
-------------------------------------------------
Company: Google
Candidate: Priya Sharma

Candidate Skills:
- Python
- Java
- Machine Learning
- SQL
- React

Company Requirements:
- Python
- Scikit-learn
- Deep Learning
- Prolog Programming
- OOPS

Missing Skills:

1. Scikit-learn
   Course Title: Machine Learning with Scikit-learn
   Provider: SWAYAM
   Duration: 8 weeks
   Link: https://swayam.gov.in/course/...

2. Deep Learning
   Course Title: Deep Learning Fundamentals
   Provider: Skill India Digital
   Duration: 10 weeks
   Link: https://www.skillindiadigital.gov.in/...

3. Prolog Programming
   Course Title: Prolog Programming
   Provider: SWAYAM
   Duration: 12 weeks
   Link: https://onlinecourses.swayam2.ac.in/nou25_cs21/preview

4. OOPS
   Course Title: Object Oriented Programming
   Provider: Skill India Digital
   Duration: 4 weeks
   Link: https://www.skillindiadigital.gov.in/courses/detail/f1b2cf37-b70d-404c-8a8a-0d406f36cf1a

-------------------------------------------------
Suggested Roadmap:
Week 1–4: Complete OOPS (4 weeks)
Week 5–12: Study Prolog Programming (12 weeks)
Week 13–20: Learn Deep Learning (10 weeks)
Week 21–28: Master Scikit-learn (8 weeks)
-------------------------------------------------
```

## Frontend Integration

The system is integrated into the Companies page with:
- **Selection Interface**: Choose company and candidate from dropdowns
- **Analysis Tools**: Analyze skill gaps and generate recommendations
- **Report Display**: View and download detailed reports
- **Real-time Processing**: Live updates during recommendation generation

## Database Structure

### Companies (11 entries)
- Tech giants: Google, Microsoft, Amazon, Apple, Meta
- Streaming services: Netflix, Spotify
- Transportation: Tesla, Uber
- Hospitality: Airbnb
- Social media: Twitter

### Candidates (10 entries)
- Gender balanced (5 male, 5 female)
- Experience levels: 0-3 years
- Skill levels: Beginner, Intermediate, Advanced
- Geographic diversity across India

### Internships (11 entries)
- One internship per company
- Duration: 8-16 weeks
- Capacity: 2-6 slots
- Skills aligned with company requirements

## Testing

Run the test script to verify functionality:

```bash
cd backend
python test_recommender.py
```

## Dependencies

- **Selenium**: Web scraping for government portals
- **WebDriver Manager**: Automatic ChromeDriver management
- **FastAPI**: REST API endpoints
- **Pydantic**: Data validation and serialization

## Fallback System

When web scraping fails, the system uses hardcoded course data:
- **Prolog Programming**: SWAYAM, 12 weeks
- **OOPS**: Skill India Digital, 4 weeks
- **Other skills**: Generic government course links

## Error Handling

- Graceful fallback when Selenium fails
- Comprehensive error messages
- Timeout handling for slow websites
- Validation for missing data

## Performance

- **Headless browsing** for faster execution
- **Respectful scraping** with delays between requests
- **Caching** of course data to avoid repeated searches
- **Parallel processing** for multiple skill searches

## Security

- **No personal data** stored or transmitted
- **Synthetic data only** for testing
- **Safe web scraping** with proper timeouts
- **Input validation** for all API endpoints
