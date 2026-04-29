# CliNote Clinical Notes Backend API

A production-ready FastAPI backend for the CliNote Clinical Notes system. Provides secure clinical note generation, transcription management, and delivery capabilities with integration to Firebase, Google Gemini, Speechmatics, and Google Cloud Storage.

## Project Structure

```
clinote/backend/
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration and settings
├── dependencies.py        # Dependency injection and auth
├── requirements.txt       # Production dependencies
├── requirements-dev.txt   # Development dependencies
├── Dockerfile             # Container configuration
├── pytest.ini             # Test configuration
├── .env.example           # Example environment variables
├── .gitignore             # Git ignore patterns
├── .dockerignore           # Docker ignore patterns
│
├── core/                  # Core business logic
│   ├── __init__.py
│   ├── api_key.py        # API key generation and hashing
│   ├── state_machine.py  # Session state transitions
│   └── note_rules.py     # Note generation rules
│
├── models/                # Pydantic data models
│   ├── __init__.py
│   ├── user.py           # User models
│   ├── patient.py        # Patient models
│   ├── session.py        # Session models
│   ├── note.py           # Clinical note models
│   ├── delivery.py       # Email delivery models
│   └── settings.py       # Practice settings models
│
├── services/              # Business service layer
│   ├── __init__.py
│   ├── firestore_service.py      # Firestore CRUD operations
│   ├── speechmatics_service.py   # Speechmatics transcription API
│   ├── gemini_service.py         # Google Gemini note generation
│   ├── gcs_service.py            # Google Cloud Storage operations
│   ├── email_service.py          # SMTP email delivery
│   └── docx_service.py           # Word document generation
│
├── routers/               # API route handlers
│   ├── __init__.py
│   ├── health.py         # Health check endpoint
│   ├── users.py          # User management endpoints
│   ├── patients.py       # Patient management endpoints
│   ├── sessions.py       # Clinical session endpoints
│   ├── audio.py          # Audio upload and management
│   ├── transcription.py  # Transcription retrieval
│   ├── notes.py          # Clinical note endpoints
│   ├── delivery.py       # Email delivery endpoints
│   ├── settings.py       # Practice settings endpoints
│   └── webhooks.py       # Webhook handlers (Speechmatics)
│
└── tests/                 # Test suite
    ├── __init__.py
    ├── conftest.py       # Pytest fixtures and configuration
    ├── test_health.py    # Health check tests
    ├── test_sessions.py  # Session management tests
    └── test_notes.py     # Note generation tests
```

## Features

### Authentication
- API Key authentication using `X-API-Key` header
- SHA-256 hashing with in-process caching
- Per-practice isolation via API key scoping

### Session Management
- Clinical session creation and lifecycle management
- State machine enforcing valid state transitions
- Session metadata (patient, doctor, session type, flags)

### Audio Processing
- Secure audio file upload to Google Cloud Storage
- Integration with Speechmatics for automatic transcription
- Signed URL generation for transcription service access

### Note Generation
- Automatic generation of 5 clinical note types:
  - SOAP Notes
  - Patient Summary Letters
  - Referral Letters
  - Thank You Letters (to referring GPs)
  - Appointment Notes
- Google Gemini 2.0 Flash for intelligent content generation
- Configurable prompts per practice
- Version control and edit history

### Note Approval & Delivery
- Multi-stage approval workflow
- Email delivery with Word document attachments
- Default routing rules per note type
- Recipient management and customization

### Practice Management
- Settings and configuration management
- Template customization
- Recipient list management
- Default routing policies

## Requirements

### Python 3.12+
```bash
pip install -r requirements.txt
```

### Environment Variables
Copy `.env.example` to `.env` and configure:

```bash
# GCP Configuration
GCP_PROJECT_ID=your-project-id
GCP_REGION=europe-west1
GCS_AUDIO_BUCKET=your-audio-bucket
GCS_AUDIO_RETENTION_DAYS=30

# Firebase
FIRESTORE_DATABASE_ID=(default)
GOOGLE_APPLICATION_CREDENTIALS=/path/to/serviceAccountKey.json

# Environment
ENVIRONMENT=development
VERSION=1.0.0
CORS_ORIGINS=*
API_KEY_CACHE_TTL_S=60

# Google Gemini
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.0-flash
GEMINI_TEMPERATURE=0.3

# Speechmatics
SPEECHMATICS_API_KEY=your-speechmatics-api-key
SPEECHMATICS_WEBHOOK_SECRET=your-webhook-secret
SPEECHMATICS_BASE_URL=https://asr.api.speechmatics.com/v2

# SMTP Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@example.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@clinote.co.uk

# Webhooks
WEBHOOK_BASE_URL=https://your-api-domain.com/webhooks/speechmatics
```

## Installation & Running

### Local Development

1. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt  # For testing
```

3. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. **Initialize Firebase:**
```bash
# Set GOOGLE_APPLICATION_CREDENTIALS environment variable
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/serviceAccountKey.json
```

5. **Run development server:**
```bash
python main.py
# Or with uvicorn directly:
uvicorn main:app --reload --host 0.0.0.0 --port 8080
```

6. **Access API documentation:**
- Swagger UI: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc

### Docker Deployment

1. **Build image:**
```bash
docker build -t clinote-backend:1.0.0 .
```

2. **Run container:**
```bash
docker run \
  -e GCP_PROJECT_ID=your-project-id \
  -e GEMINI_API_KEY=your-key \
  -e SPEECHMATICS_API_KEY=your-key \
  -e SMTP_HOST=smtp.gmail.com \
  -e SMTP_USER=your-email \
  -e SMTP_PASSWORD=your-password \
  -v /path/to/serviceAccountKey.json:/app/credentials.json \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json \
  -p 8080:8080 \
  clinote-backend:1.0.0
```

### Google Cloud Run Deployment

```bash
# Build and push to Container Registry
gcloud builds submit --tag gcr.io/PROJECT_ID/clinote-backend:1.0.0

# Deploy to Cloud Run
gcloud run deploy clinote-backend \
  --image gcr.io/PROJECT_ID/clinote-backend:1.0.0 \
  --platform managed \
  --region europe-west1 \
  --set-env-vars="GCP_PROJECT_ID=PROJECT_ID,GEMINI_API_KEY=...,..." \
  --service-account clinote-backend@PROJECT_ID.iam.gserviceaccount.com
```

## API Endpoints

### Authentication
All endpoints require `X-API-Key` header with a valid API key.

### Health & Status
- `GET /health` - Health check with Firestore connectivity

### Users (v1)
- `GET /v1/users/me` - Get current user
- `PATCH /v1/users/me` - Update current user
- `GET /v1/users` - List practice users
- `POST /v1/users` - Create user (returns API key)
- `DELETE /v1/users/{user_id}` - Deactivate user

### Patients (v1)
- `GET /v1/patients` - List patients (with search, pagination)
- `POST /v1/patients` - Create patient
- `GET /v1/patients/{patient_id}` - Get patient
- `PATCH /v1/patients/{patient_id}` - Update patient
- `DELETE /v1/patients/{patient_id}` - GDPR redaction

### Sessions (v1)
- `POST /v1/sessions` - Create session
- `GET /v1/sessions` - List sessions (with filters)
- `GET /v1/sessions/{session_id}` - Get session
- `PATCH /v1/sessions/{session_id}` - Update session
- `DELETE /v1/sessions/{session_id}` - Cancel session

### Audio (v1)
- `POST /v1/sessions/{session_id}/audio` - Upload audio
- `POST /v1/sessions/{session_id}/audio/retry` - Retry transcription

### Transcription (v1)
- `GET /v1/sessions/{session_id}/transcription` - Get transcript

### Notes (v1)
- `POST /v1/sessions/{session_id}/notes/generate` - Trigger generation (webhook)
- `GET /v1/sessions/{session_id}/notes` - List session notes
- `GET /v1/sessions/{session_id}/notes/{note_id}` - Get note
- `PATCH /v1/sessions/{session_id}/notes/{note_id}` - Update note content
- `POST /v1/sessions/{session_id}/notes/{note_id}/approve` - Approve note
- `POST /v1/sessions/{session_id}/notes/approve-all` - Approve all ready notes

### Delivery (v1)
- `POST /v1/sessions/{session_id}/send` - Send approved notes
- `GET /v1/sessions/{session_id}/deliveries` - Get delivery history

### Settings (v1)
- `GET /v1/settings` - Get practice settings
- `PATCH /v1/settings` - Update settings
- `GET /v1/settings/templates` - List note templates
- `PATCH /v1/settings/templates/{template_id}` - Update template
- `GET /v1/settings/recipients` - List recipients
- `POST /v1/settings/recipients` - Create recipient
- `PATCH /v1/settings/recipients/{recipient_id}` - Update recipient
- `DELETE /v1/settings/recipients/{recipient_id}` - Delete recipient

### Webhooks
- `POST /webhooks/speechmatics` - Speechmatics job completion webhook

## Response Format

All responses follow a consistent envelope format:

### Success Response
```json
{
  "success": true,
  "data": {
    // Resource data
  }
}
```

### Error Response
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message"
  }
}
```

## Testing

### Run all tests
```bash
pytest
```

### Run specific test file
```bash
pytest tests/test_sessions.py -v
```

### Run with coverage
```bash
pytest --cov=./ --cov-report=html
```

### Test fixtures available in `conftest.py`:
- `client` - TestClient with mocked dependencies
- `mock_firestore` - Mocked Firestore client
- `mock_api_key_dep` - Mocked authentication
- `sample_patient` - Sample patient data
- `sample_session` - Sample session data
- `sample_note` - Sample note data
- `sample_user` - Sample user data

## Architecture

### Authentication & Authorization
- API Key-based authentication with SHA-256 hashing
- Per-practice data isolation via `practice_id` scoping
- In-process caching for key validation (configurable TTL)

### Data Flow

1. **Session Creation**: User creates clinical session for patient
2. **Audio Upload**: Frontend records and uploads audio to GCS
3. **Transcription**: Audio submitted to Speechmatics via async job
4. **Webhook**: Speechmatics notifies backend of completion
5. **Generation**: Gemini generates notes using transcript
6. **Approval**: Clinician reviews and approves notes
7. **Delivery**: Approved notes sent via email with Word attachments

### State Machine
Valid session state transitions:
```
created → recording → uploaded → transcribing → generating → review → sending → completed
  ↓                      ↓           ↓           ↓          ↓
cancelled             failed      failed      failed     failed

completed → (terminal)
cancelled → (terminal)
failed → (terminal)
```

### Service Architecture
- **FirestoreService**: Async wrapper around Firebase Admin SDK
- **SpeechmaticsService**: Batch transcription API integration
- **GeminiService**: LLM-based note generation
- **GCSService**: Cloud storage operations
- **EmailService**: SMTP with attachment delivery
- **DocxService**: Word document generation

## Security Best Practices

1. **API Keys**: Never commit raw keys; use environment variables
2. **Firebase Credentials**: Store in secure vault (GCP Secret Manager)
3. **CORS**: Configure allowed origins in settings
4. **GDPR**: Patient redaction for data deletion requests
5. **Audit**: Maintain version history and approval tracking
6. **Secrets**: Use .env with .gitignore for local development

## Performance Considerations

1. **Caching**: In-process API key cache with configurable TTL
2. **Async/Await**: All I/O operations are non-blocking
3. **Batch Processing**: Note generation parallelized with asyncio.gather
4. **Background Tasks**: Email delivery runs asynchronously
5. **Firestore**: Indexed queries for patient/session searches

## Monitoring & Logging

### Health Check
`GET /health` returns system status and Firestore connectivity.

### Logging
Implement logging using Python's `logging` module for:
- Authentication failures
- API errors
- Service integration issues
- Background task failures

Recommended: Use Google Cloud Logging for production deployments.

## Error Handling

All errors return structured responses with codes:
- `INVALID_API_KEY` - Authentication failed
- `SESSION_NOT_FOUND` - Session doesn't exist
- `PATIENT_NOT_FOUND` - Patient doesn't exist
- `WRONG_SESSION_STATE` - Invalid state transition
- `AUDIO_UPLOAD_FAILED` - Audio upload error
- `TRANSCRIPTION_FAILED` - Speechmatics error
- `GENERATE_NOTES_FAILED` - Gemini error
- `SEND_FAILED` - Email delivery error

## Contributing

Follow these patterns when adding new endpoints:

1. **Create Pydantic model** in `models/`
2. **Implement service logic** in `services/`
3. **Add router** in `routers/`
4. **Include tests** in `tests/`
5. **Update this README**

## License

Proprietary - CliNote Clinical Notes System

## Support

For issues and questions, contact the development team.
