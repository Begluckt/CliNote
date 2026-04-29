'use client'

import { useRecorder } from '@/hooks/useRecorder'
import { formatDuration } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { Mic, Square } from 'lucide-react'

interface RecordButtonProps {
  onStop: (blob: Blob, durationSeconds: number) => void
  disabled?: boolean
}

export function RecordButton({ onStop, disabled = false }: RecordButtonProps) {
  const recorder = useRecorder()

  const handleStart = async () => {
    try {
      await recorder.start()
    } catch (err) {
      console.error('Failed to start recording:', err)
    }
  }

  const handleStop = async () => {
    try {
      const blob = await recorder.stop()
      onStop(blob, recorder.duration)
      recorder.reset()
    } catch (err) {
      console.error('Failed to stop recording:', err)
    }
  }

  if (recorder.error) {
    return (
      <div className="text-center py-8">
        <div className="text-danger text-sm font-medium">{recorder.error}</div>
        <p className="text-gray-600 text-xs mt-2">
          Please check your microphone permissions and try again.
        </p>
      </div>
    )
  }

  if (recorder.isRecording) {
    return (
      <div className="flex flex-col items-center gap-6">
        {/* Timer */}
        <div className="text-5xl font-mono font-bold text-navy dark:text-white">
          {formatDuration(recorder.duration)}
        </div>

        {/* Waveform Visualization */}
        <div className="flex items-center justify-center gap-1 h-24">
          {Array.from({ length: 20 }).map((_, i) => (
            <div
              key={i}
              className="w-1 bg-primary rounded-full transition-all duration-100"
              style={{
                height: `${Math.max(
                  8,
                  (recorder.audioLevel / 100) * 96 * Math.random()
                )}px`,
              }}
            />
          ))}
        </div>

        {/* Stop Button */}
        <Button
          onClick={handleStop}
          variant="destructive"
          size="lg"
          className="w-40 h-40 rounded-full"
        >
          <Square className="h-8 w-8 fill-current" />
        </Button>

        <p className="text-sm text-gray-600 dark:text-gray-400">
          Click to stop recording
        </p>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center gap-6">
      <p className="text-gray-600 dark:text-gray-400 text-sm">
        Ready to record the clinical session
      </p>

      {/* Start Button */}
      <Button
        onClick={handleStart}
        variant="default"
        size="lg"
        disabled={disabled}
        className="w-40 h-40 rounded-full"
      >
        <Mic className="h-8 w-8" />
      </Button>

      <p className="text-sm text-gray-600 dark:text-gray-400">
        Click to start recording
      </p>
    </div>
  )
}
