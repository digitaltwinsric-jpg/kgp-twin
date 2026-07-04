import { useEffect, useRef } from 'react'
import * as Cesium from 'cesium'
import { buildings } from '../data/buildings'

// Optional: Set your Cesium Ion token here for premium imagery/terrain
// Cesium.Ion.defaultAccessToken = 'your_token_here'

export function useCesium(containerRef) {
  const viewerRef = useRef(null)

  useEffect(() => {
    if (!containerRef.current || viewerRef.current) return

    try {
      // Initialize the Viewer with basic settings
      viewerRef.current = new Cesium.Viewer(containerRef.current, {
        baseLayerPicker: false,
        animation: false,
        fullscreenButton: false,
        geocoder: false,
        homeButton: false,
        sceneModePicker: false,
        timeline: false,
        navigationHelpButton: false,
        infoBox: false,
        // Use default Bing Maps imagery
      })

      const viewer = viewerRef.current

      // Safety check
      if (!viewer || viewer.isDestroyed()) return

      // Set dark background
      viewer.scene.backgroundColor = Cesium.Color.fromCssColorString('#0a0e17')

      // Center camera on IIT Kharagpur
      viewer.camera.flyTo({
        destination: Cesium.Cartesian3.fromDegrees(87.3097, 22.3193, 1500.0),
        orientation: {
          heading: Cesium.Math.toRadians(0),
          pitch: Cesium.Math.toRadians(-45.0),
        },
      })

      // Add Building Footprints as GeoJSON
      Cesium.GeoJsonDataSource.load(buildings, {
        stroke: Cesium.Color.WHITE,
        fill: Cesium.Color.fromCssColorString('#00FF88').withAlpha(0.7),
        strokeWidth: 2,
      }).then(dataSource => {
        // Safety check before adding
        if (!viewer || viewer.isDestroyed()) return

        // Extrude each polygon for 3D effect
        dataSource.entities.values.forEach(entity => {
          if (entity.polygon) {
            const height = entity.properties?.height?.getValue() || 20
            entity.polygon.height = height
            entity.polygon.extrudedHeight = 0
          }
        })

        viewer.dataSources.add(dataSource)

        // Store reference for later manipulation
        viewer._buildingDataSource = dataSource
      }).catch(err => {
        console.warn('Failed to load buildings GeoJSON:', err)
      })

      // Cleanup on unmount
      return () => {
        if (viewerRef.current && !viewerRef.current.isDestroyed()) {
          viewerRef.current.destroy()
        }
        viewerRef.current = null
      }
    } catch (error) {
      console.error('Cesium initialization failed:', error)
    }
  }, [containerRef])

  return viewerRef
}
