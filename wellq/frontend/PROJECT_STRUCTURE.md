# WellQ Frontend - Project Structure

## Complete File Listing

### Configuration Files

| File | Purpose |
|------|---------|
| `package.json` | Dependencies and scripts |
| `tsconfig.json` | TypeScript configuration |
| `next.config.ts` | Next.js configuration |
| `tailwind.config.ts` | Tailwind CSS configuration |
| `postcss.config.js` | PostCSS configuration |
| `.eslintrc.json` | ESLint configuration |
| `.gitignore` | Git ignore patterns |
| `.dockerignore` | Docker ignore patterns |
| `.env.local` | Local environment variables |
| `.env.local.example` | Environment variables template |
| `Dockerfile` | Docker image definition |
| `SETUP.md` | Setup and configuration guide |

### Application Layout

```
src/app/
├── globals.css                 # Global styles and Tailwind directives
├── layout.tsx                  # Root layout with AppShell
├── page.tsx                    # Home page (redirects to sessions)
│
├── sessions/                   # Session management
│   ├── page.tsx               # Sessions list with filters
│   ├── new/page.tsx           # Create new session
│   └── [id]/                  # Session workflow
│       ├── record/page.tsx     # Recording interface
│       ├── processing/page.tsx # Processing status
│       ├── review/page.tsx     # Note review & approval
│       ├── send/page.tsx       # Send confirmation
│       └── done/page.tsx       # Completion & delivery log
│
├── patients/                   # Patient management
│   ├── page.tsx               # Patients list with search
│   └── new/page.tsx           # Create new patient
│
└── settings/page.tsx          # Practice settings
```

### Components

#### UI Components (`src/components/ui/`)

Base components from shadcn/ui:

| Component | Features |
|-----------|----------|
| `button.tsx` | Variants: default, outline, ghost, destructive, success |
| `badge.tsx` | Variants: default, secondary, destructive, success, warning |
| `card.tsx` | Card, CardHeader, CardTitle, CardDescription, CardContent |
| `dialog.tsx` | Modal dialog with Radix UI |
| `toast.tsx` | Toast notifications |
| `toaster.tsx` | Toast container |

#### Layout Components (`src/components/layout/`)

| Component | Purpose |
|-----------|---------|
| `Topbar.tsx` | Header with language/theme switcher |
| `Sidebar.tsx` | Navigation menu (responsive) |
| `AppShell.tsx` | Main layout wrapper |

#### Session Components (`src/components/sessions/`)

| Component | Purpose |
|-----------|---------|
| `RecordButton.tsx` | Audio recording interface |
| `SessionCard.tsx` | Session list card |

#### Note Components (`src/components/notes/`)

| Component | Purpose |
|-----------|---------|
| `NoteCard.tsx` | Individual note with edit/approve |
| `NoteGrid.tsx` | Grid of notes with progress bar |

### Hooks (`src/hooks/`)

| Hook | Purpose |
|------|---------|
| `useRecorder.ts` | MediaRecorder wrapper for audio recording |
| `useNotes.ts` | Real-time Firestore notes subscription |
| `useSession.ts` | Real-time Firestore session subscription |
| `useToast.ts` | Toast notification system |

### Libraries (`src/lib/`)

| File | Purpose |
|------|---------|
| `api.ts` | WellQ API client class |
| `firebase.ts` | Firebase initialization and Firestore helpers |
| `utils.ts` | Utility functions (formatting, labels, colors) |

### Types (`src/types/`)

| File | Purpose |
|------|---------|
| `index.ts` | TypeScript interfaces for all data types |

## Page Routes

### Sessions Workflow (Linear Flow)

```
/sessions                          # List all sessions
├── /sessions/new                  # Create new session
│   └── /sessions/{id}/record      # Record audio (Step 1)
│       └── /sessions/{id}/processing  # Process audio (Step 2)
│           └── /sessions/{id}/review  # Review notes (Step 3)
│               └── /sessions/{id}/send # Send confirmation (Step 4)
│                   └── /sessions/{id}/done # Completion (Step 5)
```

### Patient Management

```
/patients                          # List all patients
└── /patients/new                  # Create new patient
```

### Administration

```
/settings                          # Practice settings
```

## Data Flow

### Session Creation

```
User clicks "New Session"
  ↓
/sessions/new (form)
  ↓
API: POST /sessions (creates session in backend & Firestore)
  ↓
/sessions/[id]/record (recording interface)
```

### Recording & Processing

```
User clicks "Start Recording"
  ↓
useRecorder() hook (MediaRecorder)
  ↓
User clicks "Stop"
  ↓
API: POST /sessions/{id}/audio (uploads Blob)
  ↓
Backend processes: Upload → Transcribe → Generate Notes
Firestore updated with session state changes
  ↓
/sessions/[id]/processing (watches Firestore)
Real-time updates: uploaded → transcribing → generating → review
  ↓
useSession() hook (Firestore listener) detects state="review"
Auto-redirects to /sessions/[id]/review
```

### Note Review & Approval

```
/sessions/[id]/review
  ↓
useNotes() hook (Firestore listener) fetches notes
  ↓
User edits/approves individual notes
  ↓
NoteCard calls onApprove/onEdit
  ↓
API: POST /sessions/{id}/notes/{nid}/approve
API: PATCH /sessions/{id}/notes/{nid}
  ↓
Firestore updates notes
useNotes() listener updates UI
  ↓
User clicks "Proceed to Send"
  ↓
Router.push /sessions/[id]/send
```

### Delivery

```
/sessions/[id]/send
  ↓
User reviews summary (approved count, recipients)
  ↓
User clicks "Confirm & Send"
  ↓
API: POST /sessions/{id}/send
  ↓
Backend queues deliveries
Firestore updated with delivery status
  ↓
Router.push /sessions/[id]/done
  ↓
API: GET /sessions/{id}/deliveries
useEffect() fetches and displays delivery log
```

## API Integration

### Request Pattern

All API calls follow this pattern:

```typescript
// 1. Create API client
const api = new WellQApi()

// 2. Include API key header
// X-API-Key: ${NEXT_PUBLIC_API_KEY}

// 3. Call method
const session = await api.createSession({ ... })

// 4. Handle response/errors
try {
  // Success
} catch (err) {
  toast({ title: 'Error', description: err.message })
}
```

### Environment Variables

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/v1
NEXT_PUBLIC_API_KEY=wq_live_your_api_key_here

NEXT_PUBLIC_FIREBASE_API_KEY=...
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=...
NEXT_PUBLIC_FIREBASE_PROJECT_ID=...
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=...
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=...
NEXT_PUBLIC_FIREBASE_APP_ID=...
```

## Build Output

```
.next/standalone/       # Standalone build output for Cloud Run
.next/static/          # Static files
public/                # Public assets
```

## Key Technologies

| Technology | Usage |
|-----------|-------|
| Next.js 14 | App Router, SSR, API routes |
| React 18 | UI framework |
| TypeScript | Type safety |
| Tailwind CSS | Styling |
| shadcn/ui | UI components |
| Radix UI | Accessible primitives |
| Firebase | Real-time database |
| Firestore | Document database |
| Fetch API | HTTP requests |
| MediaRecorder API | Audio recording |
| Web Audio API | Audio analysis |

## Performance Considerations

- **Code Splitting**: Next.js automatically splits by route
- **Image Optimization**: Ready for next/image if needed
- **Real-time Updates**: Firestore listeners only on active pages
- **Lazy Loading**: Routes loaded on demand
- **CSS**: Tailwind generates only used styles
- **Minification**: Automatic in production builds

## Browser APIs Used

- `navigator.mediaDevices.getUserMedia()` - Microphone access
- `MediaRecorder` - Audio recording
- `AudioContext` / `AnalyserNode` - Audio visualization
- `localStorage` - Theme & language preferences
- `fetch()` - API communication

## Responsive Design

- Mobile-first approach
- Sidebar collapses on mobile
- Grid layouts adapt (1 → 2 columns)
- Touch-friendly button sizes (40px minimum)
- Proper viewport scaling

## Accessibility Features

- Semantic HTML (nav, main, section)
- ARIA labels where needed
- Keyboard navigation
- Focus indicators
- Color contrast compliance
- Screen reader support

## State Management

- React hooks (useState, useEffect)
- Custom hooks for complex logic
- Context via layout/shell
- Firestore for data persistence
- localStorage for UI preferences

## Error Handling

- Try-catch blocks in async operations
- User-friendly toast messages
- Console logging for debugging
- Graceful fallbacks
- Loading states while fetching

## Code Quality

- TypeScript strict mode
- ESLint configured
- No `any` types
- Proper error typing
- Comprehensive interfaces
