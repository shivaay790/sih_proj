# 🤖 Conversational & Dispute Bot System

A comprehensive AI-powered conversational assistant for candidate support and dispute resolution, featuring multilingual voice/text support, RAG-based knowledge retrieval, and structured dispute management.

## 🌟 Features

### Core Functionality
- **Multilingual Support**: English, Hindi, Spanish, French
- **Voice Integration**: Speech-to-Text (STT) and Text-to-Speech (TTS)
- **RAG System**: Retrieval Augmented Generation with vector embeddings
- **Dispute Management**: Structured workflow with SLA tracking
- **Audit Logging**: Comprehensive audit trail for all actions
- **Real-time Chat**: Interactive conversation interface

### Advanced Features
- **Intent Recognition**: Automatic classification of user queries
- **Evidence-based Responses**: All answers backed by source documents
- **Priority-based SLA**: Automatic priority assignment and deadline tracking
- **Human Escalation**: Seamless handoff to human reviewers
- **Floating UI**: Persistent chat bubble with unread notifications
- **Mobile Responsive**: Optimized for desktop and mobile devices

## 🏗️ Architecture

### Backend Components
```
backend/
├── bot_models.py          # Pydantic data models
├── rag_system.py          # RAG with sentence transformers
├── bot_service.py         # Core conversation logic
├── dispute_manager.py     # Dispute workflow management
├── bot_api.py            # FastAPI endpoints
└── test_bot_system.py    # Comprehensive tests
```

### Frontend Components
```
frontend/src/
├── components/
│   ├── BotChat.jsx           # Main chat interface
│   ├── DisputeForm.jsx       # Dispute submission form
│   ├── BotFloatingBubble.jsx # Persistent chat bubble
│   ├── VoiceRecorder.jsx     # STT functionality
│   └── TextToSpeech.jsx      # TTS functionality
└── pages/
    └── BotPage.jsx           # Bot dashboard page
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Start the System
```bash
# Option 1: Start everything at once
python start_bot_system.py

# Option 2: Start individually
python main.py          # Main backend (port 8000)
python bot_api.py       # Bot API (port 8001)
```

### 3. Start Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Access the System
- **Main Application**: http://localhost:3000
- **Bot Interface**: http://localhost:3000/bot
- **Bot API**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs

## 📡 API Endpoints

### Chat & Conversation
- `POST /chat` - Send message to bot
- `GET /conversation/{id}` - Get conversation history
- `POST /voice` - Process voice input

### Dispute Management
- `POST /dispute` - Create new dispute
- `GET /dispute/{id}` - Get dispute details
- `GET /disputes/user/{user_id}` - Get user's disputes
- `POST /dispute/{id}/assign` - Assign to reviewer
- `POST /dispute/{id}/resolve` - Resolve dispute

### Profile & Data
- `POST /profile` - Create/update profile
- `GET /profile/{user_id}` - Get user profile
- `GET /audit-logs` - Get audit trail

## 🎯 Usage Examples

### Basic Chat
```javascript
const response = await fetch('http://localhost:8001/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: 'user123',
    message: 'How does the application process work?',
    language: 'en'
  })
});
```

### Create Dispute
```javascript
const dispute = await fetch('http://localhost:8001/dispute', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    user_id: 'user123',
    dispute_type: 'scoring',
    description: 'My test score seems incorrect',
    evidence: [{ type: 'test_result', score: 45, expected: 85 }]
  })
});
```

## 🔧 Configuration

### RAG System
- **Model**: `all-MiniLM-L6-v2` (sentence-transformers)
- **Similarity Threshold**: 0.45
- **Max Results**: 10 per query

### Dispute SLA
- **Low Priority**: 72 hours
- **Medium Priority**: 48 hours
- **High Priority**: 24 hours
- **Urgent**: 8 hours

### Voice Features
- **STT**: Web Speech API
- **TTS**: Speech Synthesis API
- **Languages**: en, hi, es, fr

## 🧪 Testing

Run comprehensive tests:
```bash
python test_bot_system.py
```

Test coverage includes:
- RAG system functionality
- Bot service message processing
- Dispute management workflow
- End-to-end integration
- Performance benchmarks

## 🔒 Security & Privacy

### Data Protection
- **PII Redaction**: Automatic redaction of sensitive information
- **Consent Management**: Granular consent levels
- **Audit Logging**: Immutable audit trail
- **Access Control**: Role-based permissions

### Compliance
- **GDPR Ready**: Data portability and deletion
- **Audit Trail**: Complete action logging
- **Transparency**: Source attribution for all responses

## 📊 Monitoring & Analytics

### Health Checks
- `GET /health` - System health status
- RAG system availability
- Database connectivity
- Service dependencies

### Metrics
- Response times
- Dispute resolution rates
- SLA compliance
- User satisfaction scores

## 🚀 Deployment

### Production Setup
1. **Environment Variables**:
   ```bash
   export SENTENCE_TRANSFORMERS_CACHE=/path/to/cache
   export SPACY_MODEL_PATH=/path/to/models
   ```

2. **Database**: Configure persistent storage for:
   - Conversation history
   - Dispute tickets
   - Audit logs
   - User profiles

3. **Load Balancing**: Use nginx or similar for:
   - Multiple bot API instances
   - SSL termination
   - Rate limiting

### Docker Deployment
```dockerfile
FROM python:3.9-slim
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "start_bot_system.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:
- Create GitHub issue
- Check API documentation at `/docs`
- Review test cases for usage examples
- Contact system administrators

---

**Built with ❤️ for transparent, fair, and efficient candidate support**
