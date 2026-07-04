import React, { useEffect, useState, useRef } from 'react'
import { DEMO_EVENTS } from '../data/demoEvents'

export default function DemoOverlay({ isDemoMode, demoStep, onStepChange }) {
  const [elapsed, setElapsed] = useState(0)
  const timerRef = useRef(null)

  useEffect(() => {
    if (!isDemoMode) {
      setElapsed(0)
      if (timerRef.current) {
        clearInterval(timerRef.current)
        timerRef.current = null
      }
      return
    }

    timerRef.current = setInterval(() => {
      setElapsed(prev => {
        const next = prev + 1

        // Check if we should advance to next step
        const nextEvent = DEMO_EVENTS.find(e => e.time === next)
        if (nextEvent) {
          const stepIndex = DEMO_EVENTS.indexOf(nextEvent)
          // Use setTimeout to avoid setState during render
          setTimeout(() => onStepChange(stepIndex), 0)
        }

        return next
      })
    }, 1000)

    return () => {
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }
  }, [isDemoMode, onStepChange])

  if (!isDemoMode) return null

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  const currentEvent = DEMO_EVENTS[demoStep] || DEMO_EVENTS[0]

  return (
    <div className="fixed top-20 right-6 z-50">
      <div className="sidebar-glass rounded-lg p-4 w-72">
        {/* Demo Header */}
        <div className="flex items-center gap-2 mb-3">
          <div className="w-2 h-2 rounded-full bg-cyber-yellow animate-pulse"></div>
          <span className="text-sm font-medium text-cyber-yellow">DEMO MODE</span>
        </div>

        {/* Timer */}
        <div className="text-3xl font-mono text-cyber-blue mb-3 glow-text">
          {formatTime(elapsed)}
        </div>

        {/* Current Event */}
        <div className="space-y-2">
          <div className="text-xs text-gray-400">Current Event:</div>
          <div className={`text-sm font-medium ${
            currentEvent.type === 'flood' ? 'text-cyber-blue' :
            currentEvent.type === 'energy_anomaly' ? 'text-cyber-red' :
            'text-cyber-green'
          }`}>
            {currentEvent.message}
          </div>
        </div>

        {/* Event Timeline */}
        <div className="mt-4 space-y-2">
          {DEMO_EVENTS.map((event, i) => (
            <div
              key={i}
              className={`flex items-center gap-2 text-xs ${
                i <= demoStep ? 'text-gray-300' : 'text-gray-600'
              }`}
            >
              <div className={`w-2 h-2 rounded-full ${
                i === demoStep ? 'bg-cyber-yellow animate-pulse' :
                i < demoStep ? 'bg-cyber-green' : 'bg-gray-600'
              }`}></div>
              <span className="w-8">{formatTime(event.time)}</span>
              <span className="truncate">{event.type}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
