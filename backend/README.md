# Backend API

FastAPI-based backend for the Recommendation System.

## Setup

1. Create virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the server:
   ```bash
   uvicorn main:app --reload
   ```

## API Documentation

Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Endpoints

- `GET /` - Health check
- `GET /companies` - Get all companies
- `GET /test-questions` - Get skill assessment questions
- `POST /parse-resume` - Simulate resume parsing
- `POST /submit-test` - Submit test and get roadmap
- `POST /skip-test` - Skip test and get roadmap
