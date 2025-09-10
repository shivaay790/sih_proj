# 🚀 Smart India Hackathon - Internship Recommendation System

## Quick Start Guide

### **Option 1: Start All Servers (Recommended)**
Double-click `start_all_servers.bat` to start all servers automatically.

### **Option 2: Start Individual Servers**

#### **Terminal 1: Bot API Server**
```bash
start_bot_api.bat
```
- Starts Bot API on port 8001
- Handles conversational AI and dispute management

#### **Terminal 2: Main Backend Server**
```bash
start_main_backend.bat
```
- Starts Main Backend on port 8000
- Handles resume parsing, course scraping, and recommendations

#### **Terminal 3: Frontend Server**
```bash
start_frontend.bat
```
- Starts Frontend on port 3000
- Government-style UI for the application

## 🌐 Access URLs

- **Main Application**: http://localhost:3000
- **Bot Interface**: http://localhost:3000/bot
- **API Documentation**: http://localhost:8000/docs
- **Bot API Documentation**: http://localhost:8001/docs

## 🎯 Features

### **Government-Style UI**
- Professional design inspired by Indian government websites
- Clean, accessible interface
- Official branding and color scheme

### **AI-Powered Features**
- Resume parsing and skill extraction
- BharatSkills course scraping with Gemini validation
- MCQ question generation for missing skills
- Conversational AI with voice support

### **Comprehensive System**
- Company application flow
- Dispute management with SLA tracking
- Audit logging and transparency
- Multilingual support (English, Hindi, Spanish, French)

## 🔧 System Architecture

```
Frontend (React + Tailwind)     ←→     Main Backend (FastAPI)
     ↓                                        ↓
Bot Interface (React)           ←→     Bot API (FastAPI)
     ↓                                        ↓
Voice Features (STT/TTS)        ←→     RAG System + Dispute Manager
```

## 📋 Prerequisites

- Python 3.9+
- Node.js 16+
- Chrome/Chromium browser
- GEMINI_API_KEY environment variable

## 🛠️ Manual Setup (if needed)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Frontend Setup
```bash
cd frontend
npm install
```

## 🆘 Troubleshooting

### Bot API Not Starting
- Check if port 8001 is available
- Verify all dependencies are installed
- Check GEMINI_API_KEY is set

### Scraping Issues
- Ensure Chrome/Chromium is installed
- Check internet connection
- Verify BharatSkills website is accessible

### Frontend Issues
- Clear browser cache
- Check if port 3000 is available
- Verify Node.js version compatibility

## 📞 Support

For technical support:
- Email: support@sih.gov.in
- Phone: +91-11-2345-6789
- Documentation: http://localhost:8000/docs

---

**🇮🇳 Government of India | Ministry of Education | Smart India Hackathon**
