import React, { useState, useEffect, useCallback, useRef } from 'react'
import * as Cesium from 'cesium'
import { useCesium } from './hooks/useCesium'
import { useWebSocket } from './hooks/useWebSocket'
import Header from './components/Header'
import Sidebar from './components/Sidebar'
import ChatPanel from './components/ChatPanel'
import DemoOverlay from './components/DemoOverlay'
import { DEMO_EVENTS } from './data/demoEvents'

export default function App() {
  const cesiumContainerRef = useRef(null)
  const viewerRef = useCesium(cesiumContainerRef)

  const [isDemoMode, setIsDemoMode] = useState(false)
  const [demoStep, setDemoStep] = useState(0)
  const [auditValid, setAuditValid] = useState(null)
  const [alerts, setAlerts] = useState([])

  const { isConnected, lastAlert } = useWebSocket(!isDemoMode)

  // Handle incoming WebSocket alerts
  useEffect(() => {
    if (lastAlert && !isDemoMode) {
      // Only process alerts, not raw sensor data
      if (lastAlert.type === 'flood' || lastAlert.type === 'energy_anomaly') {
        handleAlert(lastAlert)
      }
    }
  }, [lastAlert, isDemoMode])

  const handleAlert = useCallback((alert) => {
    setAlerts(prev => [alert, ...prev].slice(0, 50))

    const viewer = viewerRef.current
    if (!viewer || viewer.isDestroyed()) return

    if (alert.type === 'flood') {
      const hierarchy = getBuildingHierarchy(alert.building_id)
      if (!hierarchy) return

      try {
        // Remove existing flood entity first to avoid duplicate ID crash
        const existing = viewer.entities.getById(`flood_${alert.building_id}`)
        if (existing) {
          viewer.entities.remove(existing)
        }

        viewer.entities.add({
          id: `flood_${alert.building_id}`,
          polygon: {
            hierarchy: hierarchy,
            height: 0,
            material: Cesium.Color.fromBytes(30, 144, 255, 128),
            outline: true,
            outlineColor: Cesium.Color.fromBytes(0, 200, 255, 200),
          }
        })

        animateFloodRise(alert.building_id, alert.depth || 1.0)
      } catch (e) {
        console.warn('[KGP-Twin] Cesium entity error:', e.message)
      }
    } else if (alert.type === 'energy_anomaly') {
      try {
        const entity = viewer.entities.getById(`building_${alert.building_id}`)
        if (entity && entity.polygon) {
          entity.polygon.material = Cesium.Color.fromBytes(255, 50, 100, 200)
        }
      } catch (e) {
        console.warn('[KGP-Twin] Cesium entity error:', e.message)
      }
    }
  }, [viewerRef, isDemoMode])

  const animateFloodRise = useCallback((buildingId, targetDepth) => {
    const viewer = viewerRef.current
    if (!viewer || viewer.isDestroyed()) return

    const startTime = Date.now()
    const duration = 5000

    const animate = () => {
      const viewer = viewerRef.current
      if (!viewer || viewer.isDestroyed()) return

      const elapsed = Date.now() - startTime
      const progress = Math.min(elapsed / duration, 1)
      const eased = 1 - Math.pow(1 - progress, 3)
      const currentHeight = targetDepth * 50 * eased

      const floodEntity = viewer.entities.getById(`flood_${buildingId}`)
      if (floodEntity) {
        floodEntity.polygon.height = currentHeight
      }

      if (progress < 1) {
        requestAnimationFrame(animate)
      }
    }

    animate()
  }, [viewerRef])

  const toggleDemoMode = useCallback(() => {
    if (isDemoMode) {
      setIsDemoMode(false)
      setDemoStep(0)
      resetBuildings()
      setAlerts([])
    } else {
      setIsDemoMode(true)
      setDemoStep(0)
      resetBuildings()
      setAlerts([])
    }
  }, [isDemoMode])

  const handleDemoStepChange = useCallback((step) => {
    setDemoStep(step)
    const event = DEMO_EVENTS[step]
    if (!event) return

    const viewer = viewerRef.current
    if (!viewer || viewer.isDestroyed()) return

    if (event.type === 'init') {
      resetBuildings()
    } else if (event.type === 'energy_anomaly') {
      const entity = viewer.entities.getById(`building_${event.building_id}`)
      if (entity) {
        entity.polygon.material = Cesium.Color.fromBytes(255, 50, 100, 200)
      }
      setAlerts(prev => [{
        type: 'energy_anomaly',
        building_id: event.building_id,
        timestamp: new Date().toISOString()
      }, ...prev])
    } else if (event.type === 'flood') {
      const hierarchy = getBuildingHierarchy(event.building_id)
      if (!hierarchy) return

      const entity = viewer.entities.add({
        id: `flood_${event.building_id}`,
        polygon: {
          hierarchy: hierarchy,
          height: 0,
          material: Cesium.Color.fromBytes(30, 144, 255, 128),
          outline: true,
          outlineColor: Cesium.Color.fromBytes(0, 200, 255, 200),
        }
      })
      animateFloodRise(event.building_id, event.data?.prediction?.depth || 1.2)
      setAlerts(prev => [{
        type: 'flood',
        building_id: event.building_id,
        depth: event.data?.prediction?.depth || 1.2,
        risk: event.data?.prediction?.risk_score || 0.85,
        timestamp: new Date().toISOString()
      }, ...prev])
    }
  }, [viewerRef, animateFloodRise])

  const resetBuildings = useCallback(() => {
    const viewer = viewerRef.current
    if (!viewer || viewer.isDestroyed()) return

    // Remove flood entities
    const floodEntities = viewer.entities.values.filter(e => e.id.startsWith('flood_'))
    floodEntities.forEach(e => viewer.entities.remove(e))

    // Reset building colors to green
    viewer.entities.values
      .filter(e => e.id.startsWith('building_'))
      .forEach(e => {
        if (e.polygon) {
          e.polygon.material = Cesium.Color.fromCssColorString('#00FF88').withAlpha(0.7)
        }
      })
  }, [viewerRef])

  const handleVerifyChain = useCallback(async () => {
    try {
      const response = await fetch('/audit/verify')
      const data = await response.json()
      setAuditValid(data.valid)
    } catch (error) {
      console.error('Audit verification failed:', error)
      setAuditValid(false)
    }
  }, [])

  return (
    <div className="h-screen w-screen overflow-hidden bg-cyber-dark">
      {/* 3D Cesium Map */}
      <div ref={cesiumContainerRef} className="fixed inset-0" />

      {/* Header */}
      <Header
        isDemoMode={isDemoMode}
        onToggleDemo={toggleDemoMode}
        wsConnected={isConnected}
      />

      {/* Sidebar */}
      <Sidebar
        alerts={alerts}
        auditValid={auditValid}
        onVerifyChain={handleVerifyChain}
        isDemoMode={isDemoMode}
        demoStep={demoStep}
      />

      {/* Demo Overlay */}
      <DemoOverlay
        isDemoMode={isDemoMode}
        demoStep={demoStep}
        onStepChange={handleDemoStepChange}
      />

      {/* AI Assistant Chat */}
      <ChatPanel />

      {/* Status Bar */}
      <div className="fixed bottom-0 left-80 right-0 h-8 z-40 sidebar-glass flex items-center justify-between px-4">
        <div className="flex items-center gap-4 text-xs text-gray-400">
          <span>IIT Kharagpur Campus</span>
          <span>|</span>
          <span>22.3193 N, 87.3097 E</span>
        </div>
        <div className="flex items-center gap-4 text-xs text-gray-400">
          <span>Sensors: 5 Active</span>
          <span>|</span>
          <span>Models: Loaded</span>
        </div>
      </div>
    </div>
  )
}

// Helper to generate polygon hierarchy from building ID
function getBuildingHierarchy(buildingId) {
  const buildingCoords = {
    'Building_A': [[87.3085, 22.3200], [87.3090, 22.3200], [87.3090, 22.3195], [87.3085, 22.3195]],
    'Building_B': [[87.3100, 22.3205], [87.3108, 22.3205], [87.3108, 22.3198], [87.3100, 22.3198]],
    'Building_C': [[87.3095, 22.3188], [87.3105, 22.3188], [87.3105, 22.3180], [87.3095, 22.3180]],
    'TechHall':  [[87.3095, 22.3188], [87.3105, 22.3188], [87.3105, 22.3180], [87.3095, 22.3180]],
  }

  const coords = buildingCoords[buildingId]
  if (!coords) return null

  // Create positions with proper height
  const positions = []
  for (const [lon, lat] of [...coords, coords[0]]) {
    positions.push(Cesium.Cartesian3.fromDegrees(lon, lat, 0))
  }

  return new Cesium.PolygonHierarchy(positions)
}
