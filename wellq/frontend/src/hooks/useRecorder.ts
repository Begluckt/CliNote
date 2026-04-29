'use client'

import { useState, useRef, useCallback, useEffect } from 'react'

export interface UseRecorderReturn {
  isRecording: boolean
  duration: number
  audioBlob: Blob | null
  audioLevel: number
  start: () => Promise<void>
  stop: () => Promise<Blob>
  reset: () => void
  error: string | null
}

export function useRecorder(): UseRecorderReturn {
  const [isRecording, setIsRecording] = useState(false)
  const [duration, setDuration] = useState(0)
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null)
  const [audioLevel, setAudioLevel] = useState(0)
  const [error, setError] = useState<string | null>(null)

  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const analyserRef = useRef<AnalyserNode | null>(null)
  const durationIntervalRef = useRef<NodeJS.Timeout | null>(null)
  const audioContextRef = useRef<AudioContext | null>(null)

  const start = useCallback(async () => {
    try {
      setError(null)
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
      })

      streamRef.current = stream

      // Set up audio analysis for visualization
      const audioContext = new (window.AudioContext ||
        (window as any).webkitAudioContext)()
      audioContextRef.current = audioContext

      const analyser = audioContext.createAnalyser()
      analyser.fftSize = 256
      const source = audioContext.createMediaStreamSource(stream)
      source.connect(analyser)
      analyserRef.current = analyser

      // Create MediaRecorder
      const recorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus',
      })
      mediaRecorderRef.current = recorder

      const chunks: BlobPart[] = []

      recorder.ondataavailable = (e) => {
        chunks.push(e.data)
      }

      recorder.onstop = () => {
        const blob = new Blob(chunks, { type: 'audio/webm' })
        setAudioBlob(blob)
      }

      recorder.start()
      setIsRecording(true)

      // Start duration timer
      durationIntervalRef.current = setInterval(() => {
        setDuration((d) => d + 1)
      }, 1000)

      // Start audio level visualization
      const dataArray = new Uint8Array(analyser.frequencyBinCount)
      const animateLevel = () => {
        analyser.getByteFrequencyData(dataArray)
        const average =
          dataArray.reduce((a, b) => a + b) / dataArray.length
        setAudioLevel(Math.min(100, (average / 255) * 150))

        if (isRecording) {
          requestAnimationFrame(animateLevel)
        }
      }
      animateLevel()
    } catch (err) {
      const message =
        err instanceof Error ? err.message : 'Failed to access microphone'
      setError(message)
      setIsRecording(false)
    }
  }, [])

  const stop = useCallback(async (): Promise<Blob> => {
    if (!mediaRecorderRef.current) {
      throw new Error('Recorder not initialized')
    }

    return new Promise((resolve) => {
      const recorder = mediaRecorderRef.current!
      recorder.onstop = () => {
        setIsRecording(false)

        if (durationIntervalRef.current) {
          clearInterval(durationIntervalRef.current)
        }

        if (streamRef.current) {
          streamRef.current.getTracks().forEach((track) => track.stop())
        }

        if (audioContextRef.current) {
          audioContextRef.current.close()
        }

        resolve(audioBlob || new Blob())
      }

      recorder.stop()
    })
  }, [audioBlob])

  const reset = useCallback(() => {
    setDuration(0)
    setAudioBlob(null)
    setAudioLevel(0)
    setError(null)
    setIsRecording(false)

    if (durationIntervalRef.current) {
      clearInterval(durationIntervalRef.current)
    }

    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop())
    }

    if (audioContextRef.current) {
      audioContextRef.current.close()
    }
  }, [])

  return {
    isRecording,
    duration,
    audioBlob,
    audioLevel,
    start,
    stop,
    reset,
    error,
  }
}
