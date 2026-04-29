import { initializeApp, getApps } from 'firebase/app'
import {
  getFirestore,
  collection,
  doc,
  onSnapshot,
  query,
  where,
  orderBy,
  Unsubscribe,
} from 'firebase/firestore'
import { Note, Session } from '@/types'

const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
}

// Initialize Firebase
const app = getApps().length ? getApps()[0] : initializeApp(firebaseConfig)
export const db = getFirestore(app)

/**
 * Subscribe to real-time updates of notes in a session
 */
export function subscribeToNotes(
  sessionId: string,
  callback: (notes: Note[]) => void
): Unsubscribe {
  const notesRef = collection(db, 'sessions', sessionId, 'notes')
  const q = query(notesRef, orderBy('created_at', 'asc'))

  return onSnapshot(
    q,
    (snapshot) => {
      const notes: Note[] = []
      snapshot.forEach((doc) => {
        notes.push({
          note_id: doc.id,
          ...doc.data(),
        } as Note)
      })
      callback(notes)
    },
    (error) => {
      console.error('Error listening to notes:', error)
      callback([])
    }
  )
}

/**
 * Subscribe to real-time updates of a session
 */
export function subscribeToSession(
  sessionId: string,
  callback: (session: Partial<Session> | null) => void
): Unsubscribe {
  const sessionRef = doc(db, 'sessions', sessionId)

  return onSnapshot(
    sessionRef,
    (doc) => {
      if (doc.exists()) {
        callback({
          session_id: doc.id,
          ...doc.data(),
        } as Partial<Session>)
      } else {
        callback(null)
      }
    },
    (error) => {
      console.error('Error listening to session:', error)
      callback(null)
    }
  )
}
