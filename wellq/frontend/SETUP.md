# WellQ Frontend - Setup Guide

## Project Overview

WellQ is a modern AI-powered clinical notes generation system. This is the Next.js 14 frontend application that provides a professional interface for recording, processing, and managing clinical notes.

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **UI Components**: shadcn/ui + Radix UI
- **Styling**: Tailwind CSS
- **Real-time Updates**: Firebase Firestore
- **API Communication**: Fetch API with custom WellQ client
- **Deployment**: Docker / Cloud Run

## Directory Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx              # Root layout
│   │   ├── page.tsx                # Redirect to sessions
│   │   ├── globals.css             # Global styles
│   │   ├── sessions/
│   │   │   ├── page.tsx            # Sessions list
│   │   │   ├── new/page.tsx        # Create session
│   │   │   └── [id]/
│   │   │       ├── record/         # Recording step
│   │   │       ├── processing/     # Processing status
│   │   │       ├── review/         # Note review
│   │   │       ├── send/           # Send confirmation
│   │   │       └── done/           # Completion
│   │   ├── patients/
│   │   │   ├── page.tsx            # Patient list
│   │   │   └── new/page.tsx        # New patient
│   │   └── settings/page.tsx       # Practice settings
│   ├── components/
│   │   ├── ui/                     # Base UI components
│   │   ├── layout/                 # App layout
│   │   ├── sessions/               # Session features
│   │   └── notes/                  # Note features
│   ├── hooks/
│   │   ├── useRecorder.ts          # Audio recording
│   │   ├── useNotes.ts             # Real-time notes
│   │   ├── useSession.ts           # Real-time session
│   │   └── useToast.ts             # Toast notifications
│   ├── lib/
│   │   ├── api.ts                  # WellQ API client
│   │   ├── firebase.ts             # Firebase setup
│   │   └── utils.ts                # Utilities
│   └── types/
│       └── index.ts                # TypeScript types
├── package.json
├── tsconfig.json
├── tailwind.config.ts
├── next.config.ts
├── Dockerfile
└── .env.local

```

## Installation & Setup

### Prerequisites

- Node.js 18+ (recommended: 20+)
- npm or yarn
- Docker (for containerized deployment)

### Local Development

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Configure environment variables**:
   ```bash
   cp .env.local.example .env.local
   ```

   Edit `.env.local` with your configuration:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000/v1
   NEXT_PUBLIC_API_KEY=your_api_key_here
   NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_key
   NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
   NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_project_id
   NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your_project.appspot.com
   NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
   NEXT_PUBLIC_FIREBASE_APP_ID=your_app_id
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:3000`

## Usage

### Recording a Session

1. Navigate to Sessions
2. Click "New Session"
3. Select patient and session type
4. Click "Start Recording" to begin recording audio
5. Speak clearly into your microphone
6. Click stop to end recording
7. Audio is uploaded and processing begins

### Processing Pipeline

The session goes through these states:
- **Uploaded**: Audio file received
- **Transcribing**: Converting speech to text
- **Generating**: Creating clinical notes from transcript
- **Review**: Notes ready for approval

### Reviewing & Approving Notes

1. Review each generated note
2. Edit if needed by clicking "Edit"
3. Click "Approve" when satisfied
4. Approve all notes or proceed with partial approval
5. Click "Proceed to Send"

### Sending Notes

1. Review delivery summary
2. Confirm recipients are correct
3. Click "Confirm & Send"
4. Track delivery status in completion view

## Building for Production

### Local Build

```bash
npm run build
npm run start
```

### Docker Build & Run

```bash
# Build image
docker build -t wellq-frontend:latest .

# Run container
docker run -p 3000:3000 \
  -e NEXT_PUBLIC_API_URL=http://api:8000/v1 \
  -e NEXT_PUBLIC_API_KEY=your_key \
  -e NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_key \
  wellq-frontend:latest
```

### Cloud Run Deployment

```bash
# Build and push to Cloud Build
gcloud builds submit --tag gcr.io/PROJECT_ID/wellq-frontend

# Deploy
gcloud run deploy wellq-frontend \
  --image gcr.io/PROJECT_ID/wellq-frontend \
  --platform managed \
  --region us-central1 \
  --set-env-vars NEXT_PUBLIC_API_URL=https://api.example.com/v1 \
  --set-env-vars NEXT_PUBLIC_API_KEY=your_key \
  --set-env-vars NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_key
```

## API Integration

The frontend communicates with the WellQ backend API at `NEXT_PUBLIC_API_URL`.

### Key Endpoints Used

```
POST   /sessions                    # Create session
GET    /sessions                    # List sessions
GET    /sessions/{id}               # Get session details
POST   /sessions/{id}/audio         # Upload audio
POST   /sessions/{id}/notes/approve # Approve note
PATCH  /sessions/{id}/notes/{nid}   # Edit note
POST   /sessions/{id}/send          # Send session
GET    /sessions/{id}/deliveries    # Get delivery status

GET    /patients                    # List patients
POST   /patients                    # Create patient
GET    /patients/{id}               # Get patient

GET    /settings                    # Get settings
PATCH  /settings                    # Update settings
```

All requests include header: `X-API-Key: ${NEXT_PUBLIC_API_KEY}`

## Real-time Updates with Firebase

The frontend uses Firestore for real-time updates:

- **Notes Collection**: `sessions/{sessionId}/notes`
- **Session Document**: `sessions/{sessionId}`

The `useNotes()` and `useSession()` hooks subscribe to Firestore and update the UI in real-time as the backend makes changes.

## Dark Mode

Dark mode is automatically detected from system preferences and can be toggled via the topbar button. Preference is saved to localStorage.

## Language Support

The UI supports English, Portuguese, and Spanish. Language can be switched via the topbar and is saved to localStorage.

## Features

### Recording
- High-quality audio capture using Web Audio API
- Real-time audio level visualization
- Graceful microphone permission handling
- Audio validation and error messages

### Processing
- Visual pipeline showing transcription → note generation
- Real-time status updates via Firestore
- Automatic navigation on completion

### Note Review
- 2-column responsive grid
- Inline editing with save/cancel
- Approval workflow with progress tracking
- Batch approve all notes

### Delivery
- Recipient confirmation
- Delivery status tracking
- Error handling and retry support
- Audit log of sent documents

### Patient Management
- Create new patients
- Search and filter
- View session history per patient

### Settings
- Practice information
- SMTP configuration
- Default routing settings

## Styling

### Design System

The application uses a professional medical design system:

- **Primary Color**: #2563EB (Blue)
- **Navy Headings**: #1E3A5F
- **Success**: #16A34A (Green)
- **Danger**: #DC2626 (Red)
- **Warning**: #D97706 (Amber)
- **Borders**: #D8DAE0
- **Light Background**: #F4F5F7
- **Dark Background**: #0F1117

### Tailwind Configuration

All colors are configured in `tailwind.config.ts` with dark mode support built-in.

## Custom Hooks

### useRecorder()
Handles microphone recording with:
- Start/stop recording
- Duration tracking
- Audio level visualization
- Error handling

### useNotes(sessionId)
Real-time Firestore subscription to notes:
- Auto-fetches notes from `sessions/{sessionId}/notes`
- Returns loading and error states
- Unsubscribes on unmount

### useSession(sessionId)
Real-time Firestore subscription to session:
- Auto-fetches from `sessions/{sessionId}`
- Tracks state transitions
- Auto-cleanup

### useToast()
Custom toast notification system:
- Success/error/default variants
- Auto-dismiss
- Manual dismiss support

## Development Notes

### Type Safety

The application is fully typed with TypeScript:
- No `any` types allowed
- Interface definitions in `src/types/index.ts`
- API response typing via generics
- Component prop typing

### Component Structure

All components follow these patterns:
- Functional components with hooks
- `'use client'` directive for client-side features
- Proper error boundaries and loading states
- Accessible semantic HTML

### API Error Handling

- All API calls wrapped in try-catch
- User-friendly error messages via toast
- Detailed error logging to console
- Graceful fallbacks

## Troubleshooting

### Microphone Permission Denied
- Check browser permissions
- Ensure HTTPS in production
- Safari requires secure context

### Firebase Connection Issues
- Verify Firebase configuration in `.env.local`
- Check Firebase project settings
- Ensure CORS is properly configured

### API Connection Refused
- Verify `NEXT_PUBLIC_API_URL` is correct
- Check backend is running
- Verify API key is correct

### Dark Mode Not Persisting
- Clear localStorage and refresh
- Check browser allows localStorage

## Performance Optimization

- Code splitting via Next.js App Router
- Image optimization (if used)
- CSS-in-JS with Tailwind (atomic CSS)
- Real-time updates via Firestore listeners
- Lazy loading of routes

## Security

- API key stored in public env (intentional - frontend only)
- No sensitive data in localStorage
- HTTPS in production
- CORS configured on backend
- Input validation on all forms

## Browser Support

- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Support & Documentation

For more information:
- Next.js docs: https://nextjs.org/docs
- TypeScript: https://www.typescriptlang.org/docs
- Tailwind CSS: https://tailwindcss.com/docs
- Firebase: https://firebase.google.com/docs
- Radix UI: https://www.radix-ui.com/docs
