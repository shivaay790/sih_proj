# Government Course Scraper

A Selenium-based scraper integrated into the backend API to fetch government courses for missing skills.

## Files

- `selenium_scraper.py` - Full Selenium scraper with web automation
- `simple_scraper.py` - Simple version without web scraping (recommended)
- `scraper_requirements.txt` - Dependencies for Selenium scraper

## API Endpoints

### POST `/generate-roadmap`
Generates a government course roadmap using the scraper.

**Response:**
```json
{
  "status": "success",
  "message": "Roadmap generated successfully",
  "roadmap_content": "GOOGLE SKILL ROADMAP\n...",
  "file_path": "google_roadmap.txt"
}
```

### GET `/roadmap-file`
Retrieves the generated roadmap file content.

**Response:**
```json
{
  "status": "success",
  "roadmap_content": "GOOGLE SKILL ROADMAP\n..."
}
```

## Usage

### Via API (Recommended)
```bash
# Generate roadmap
curl -X POST http://localhost:8000/generate-roadmap

# Get roadmap content
curl http://localhost:8000/roadmap-file
```

### Direct Python Execution
```bash
# Simple version (no dependencies)
cd backend
python simple_scraper.py

# Full Selenium version
pip install -r scraper_requirements.txt
python selenium_scraper.py
```

## What It Does

1. **Finds Missing Skills**: Compares Google requirements vs resume skills
2. **Searches Government Sites**:
   - https://bharatskills.gov.in/
   - https://www.skillindiadigital.gov.in/
   - https://swayam.gov.in/
   - https://www.ndl.gov.in/
3. **Generates Roadmap**: Creates `google_roadmap.txt` with course links

## Fixed Requirements

- **Google Required Skills**: ["Python", "Scikit-learn", "ML", "DL", "Prolog Programming", "OOPS"]
- **Resume Skills**: ["Python", "Scikit-learn", "ML", "DL"]
- **Missing Skills**: ["Prolog Programming", "OOPS"]
- **Durations**: Prolog = 12 weeks, OOPS = 4 weeks

## Frontend Integration

The scraper is integrated into the Companies page with a "Government Course Scraper" button that opens a modal to:
- Generate the roadmap
- View the content
- Download the TXT file

## Output Format

```
GOOGLE SKILL ROADMAP
==================================================

Missing Skills and Recommended Courses:

Skill: Prolog Programming
Duration: 12 weeks
Course Link: https://onlinecourses.swayam2.ac.in/nou25_cs21/preview
Source: Swayam
----------------------------------------

Skill: OOPS
Duration: 4 weeks
Course Link: https://www.skillindiadigital.gov.in/courses/detail/f1b2cf37-b70d-404c-8a8a-0d406f36cf1a
Source: Skill India Digital
----------------------------------------
```
