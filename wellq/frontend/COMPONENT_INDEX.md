# WellQ Frontend - Component Index

## UI Components

### Button (`src/components/ui/button.tsx`)
```typescript
<Button variant="default" | "outline" | "ghost" | "destructive" | "success" | "secondary" />
<Button size="default" | "sm" | "lg" | "icon" />
```
- Primary action button with multiple variants
- Supports loading state with icon
- Accessible with focus ring

### Badge (`src/components/ui/badge.tsx`)
```typescript
<Badge variant="default" | "secondary" | "destructive" | "success" | "warning" | "outline" />
```
- Inline status indicator
- Used for session states, note statuses, counts

### Card (`src/components/ui/card.tsx`)
```typescript
<Card>
  <CardHeader>
    <CardTitle>Title</CardTitle>
    <CardDescription>Description</CardDescription>
  </CardHeader>
  <CardContent>Content</CardContent>
  <CardFooter>Footer</CardFooter>
</Card>
```
- Container component with styling
- Multiple sub-components for semantic structure
- Responsive padding

### Dialog (`src/components/ui/dialog.tsx`)
```typescript
<Dialog>
  <DialogTrigger>Open</DialogTrigger>
  <DialogContent>
    <DialogHeader>
      <DialogTitle>Title</DialogTitle>
      <DialogDescription>Description</DialogDescription>
    </DialogHeader>
  </DialogContent>
</Dialog>
```
- Modal dialog with backdrop
- Keyboard closable (Esc)
- Centered and responsive

### Toast (`src/components/ui/toast.tsx` & `toaster.tsx`)
```typescript
const { toast } = useToast()
toast({
  title: "Success",
  description: "Message",
  variant: "default" | "destructive" | "success"
})
```
- Non-intrusive notifications
- Auto-dismiss in 5 seconds
- Customizable variants

## Layout Components

### Topbar (`src/components/layout/Topbar.tsx`)
- WellQ logo and branding
- Language switcher (EN/PT/ES)
- Dark/light mode toggle
- Doctor name display
- Fixed at top of page

### Sidebar (`src/components/layout/Sidebar.tsx`)
- Navigation menu
- Active route highlighting
- Responsive (collapses on mobile)
- Quick access to:
  - Sessions
  - Patients
  - Settings

### AppShell (`src/components/layout/AppShell.tsx`)
- Main layout wrapper
- Combines Topbar + Sidebar + Content
- Responsive flex layout
- Dark mode support

## Session Components

### RecordButton (`src/components/sessions/RecordButton.tsx`)
```typescript
<RecordButton onStop={(blob, duration) => {}} disabled={false} />
```
- Large circular microphone button
- Shows timer while recording
- Animated waveform visualization
- Microphone permission handling
- States: idle, recording, uploading

### SessionCard (`src/components/sessions/SessionCard.tsx`)
```typescript
<SessionCard session={session} />
```
- Session summary card
- Shows patient name, date, type
- Status badge with color coding
- Notes count
- Click to navigate to next step
- Async patient loading

## Note Components

### NoteCard (`src/components/notes/NoteCard.tsx`)
```typescript
<NoteCard 
  note={note}
  onApprove={(noteId) => {}}
  onEdit={(noteId, content) => {}}
/>
```
- Individual note display
- States: generating, ready, approved, failed
- Inline editing with textarea
- Approve button with loading state
- Edit/cancel buttons
- Note version display
- Content preview with scrolling

### NoteGrid (`src/components/notes/NoteGrid.tsx`)
```typescript
<NoteGrid
  notes={notes}
  onApprove={handleApprove}
  onEdit={handleEdit}
  onApproveAll={handleApproveAll}
  onProceed={handleProceed}
  isLoading={false}
/>
```
- 2-column responsive grid
- Progress bar (approved/total)
- Approve all button
- Proceed to send button
- Empty state handling
- Loading skeletons

## Custom Hooks

### useRecorder
```typescript
const {
  isRecording,
  duration,
  audioBlob,
  audioLevel,
  start,
  stop,
  reset,
  error
} = useRecorder()
```
- Audio recording with MediaRecorder
- Audio level visualization (0-100)
- Duration tracking
- Blob return on stop
- Error handling for permissions

### useNotes
```typescript
const { notes, loading, error } = useNotes(sessionId)
```
- Real-time Firestore subscription
- Auto-fetches `sessions/{id}/notes`
- Sorted by creation date
- Auto-cleanup on unmount
- Null-safe

### useSession
```typescript
const { session, loading, error } = useSession(sessionId)
```
- Real-time Firestore subscription
- Auto-fetches `sessions/{id}`
- Tracks state transitions
- Auto-cleanup on unmount
- Partial session type

### useToast
```typescript
const { toasts, toast, dismiss } = useToast()
```
- Context-based toast system
- Single toast at a time (TOAST_LIMIT=1)
- Auto-dismiss timer
- Manual dismiss support
- Toast queue management

## API Client

### WellQApi (`src/lib/api.ts`)

#### Session Methods
```typescript
api.createSession(data) → Promise<Session>
api.getSessions(params) → Promise<{ data: Session[], total: number }>
api.getSession(id) → Promise<Session>
api.updateSession(id, data) → Promise<Session>
api.cancelSession(id) → Promise<void>
```

#### Audio Methods
```typescript
api.uploadAudio(sessionId, file, language?) → Promise<AudioUploadResponse>
api.retryAudio(sessionId) → Promise<Session>
```

#### Note Methods
```typescript
api.getNotes(sessionId) → Promise<Note[]>
api.updateNote(sessionId, noteId, content) → Promise<Note>
api.approveNote(sessionId, noteId, comment?) → Promise<Note>
api.approveAllNotes(sessionId) → Promise<{ approved_count, skipped_count }>
api.generateNotes(sessionId, force?) → Promise<void>
```

#### Patient Methods
```typescript
api.getPatients(params) → Promise<{ data: Patient[], total: number }>
api.createPatient(data) → Promise<Patient>
api.getPatient(id) → Promise<Patient>
api.updatePatient(id, data) → Promise<Patient>
```

#### Delivery Methods
```typescript
api.sendSession(sessionId, data?) → Promise<void>
api.getDeliveries(sessionId) → Promise<Delivery[]>
```

#### Settings Methods
```typescript
api.getSettings() → Promise<PracticeSettings>
api.updateSettings(data) → Promise<PracticeSettings>
```

## Utility Functions

### Formatting (`src/lib/utils.ts`)

```typescript
cn(...inputs)                          // Merge Tailwind classes
formatDate(date)                       // "Jan 15, 2024"
formatDateTime(date)                   // "Jan 15, 2024 2:30 PM"
formatDuration(seconds)                // "14:22"
noteTypeLabel(type)                    // "SOAP Session Notes"
noteTypeIcon(type)                     // "📋"
sessionStateColor(state)               // "blue" | "green" | "red"
sessionStateLabel(state)               // "Review"
deliveryStatusBadgeColor(status)       // Color name
```

## Type Definitions

### Session Types (`src/types/index.ts`)

```typescript
type SessionState = 'created' | 'recording' | 'uploaded' | 'transcribing' 
                  | 'generating' | 'review' | 'sending' | 'completed' 
                  | 'cancelled' | 'failed'

type NoteType = 'soap_notes' | 'patient_summary_letter' | 'referral_letter' 
              | 'thankyou_letter' | 'appointment_note_2'

type NoteState = 'generating' | 'ready' | 'approved' | 'failed' | 'sent'

type DeliveryStatus = 'queued' | 'sent' | 'delivered' | 'bounced' | 'failed'
```

### Data Interfaces

```typescript
Session {
  session_id: string
  patient_id: string
  state: SessionState
  session_type: string
  flags: SessionFlags
  created_by: string
  audio_duration_s?: number
  transcript_id?: string
  notes_count: number
  approved_count: number
  created_at: string
  updated_at: string
}

Note {
  note_id: string
  session_id: string
  type: NoteType
  state: NoteState
  content: string
  version: number
  history: NoteHistory[]
  approved_by?: string
  approved_at?: string
  created_at: string
  updated_at: string
}

Patient {
  patient_id: string
  full_name: string
  dob: string
  nhs_number?: string
  email?: string
  phone?: string
  assigned_to?: string
  session_count: number
  is_active: boolean
  created_at: string
  updated_at: string
}

Delivery {
  delivery_id: string
  note_id: string
  note_type: NoteType
  recipient: string
  recipient_name: string
  status: DeliveryStatus
  sent_at?: string
  error?: string
  created_at: string
}
```

## Page Components

### Sessions List (`/sessions`)
- Filter tabs (All, Recording, Review, Completed)
- SessionCard grid
- New Session button
- Empty state

### New Session (`/sessions/new`)
- Patient selection dropdown
- Session type select
- Referred by input
- Clinical flags checkboxes
- Create button

### Record (`/sessions/[id]/record`)
- Patient info header
- RecordButton component
- Instructions card
- Upload indicator

### Processing (`/sessions/[id]/processing`)
- Status badge
- Pipeline steps (uploaded → transcribing → generating)
- Transcript preview
- Auto-redirect to review when ready

### Review (`/sessions/[id]/review`)
- NoteGrid with all notes
- Real-time updates via Firestore
- Approve/edit individual notes
- Proceed to send button

### Send (`/sessions/[id]/send`)
- Summary stats (approved count, completion %)
- Recipient table
- Delivery confirmation info
- Confirm & send button

### Done (`/sessions/[id]/done`)
- Success checkmark animation
- Session summary
- Delivery log table
- Links to create new session

### Patients List (`/patients`)
- Search/filter input
- Patient card grid
- New Patient button
- Active/inactive status badges
- Session count display

### New Patient (`/patients/new`)
- Full name input (required)
- Date of birth input (required)
- NHS number (optional)
- Email (optional)
- Phone (optional)
- Assigned to (optional)
- Create button

### Settings (`/settings`)
- Practice information form
- SMTP configuration form
- Save button

## Design System

### Colors
- Primary: #2563EB (blue)
- Navy: #1E3A5F (headings)
- Success: #16A34A (green)
- Danger: #DC2626 (red)
- Warning: #D97706 (amber)
- Border: #D8DAE0
- Surface: #FFFFFF / #0F1117 (dark)
- Secondary: #F4F5F7

### Spacing
- Components use Tailwind defaults (4px base)
- Cards: 24px padding
- Sections: 24px gap
- Buttons: 8px horizontal, 8px vertical

### Typography
- Font: system-ui, Inter
- Body: 14px regular
- Labels: 12px medium
- Titles: 24px semibold
- Card titles: 18px semibold

### Corners
- Cards: 12px (rounded-card)
- Buttons: 8px (rounded-button)
- Inputs: 8px (rounded-button)

### Shadows
- Cards: subtle shadow
- Hover: slight shadow increase
- No drop shadows on hover

## Responsive Breakpoints

- Mobile: < 768px (single column, collapsed sidebar)
- Tablet: 768px (2 columns where applicable)
- Desktop: 1024px+ (full layout)
