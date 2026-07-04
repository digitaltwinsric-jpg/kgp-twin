import React, { useEffect } from 'react';

export default function CesiumMap({ isLoaded }) {
  return (
    <div className="fixed inset-0">
      <div id="cesiumContainer" className="w-full h-full"></div>
      
      {/* Loading Overlay */}
      {!isLoaded && (
        <div className="absolute inset-0 bg-cyber-dark flex items-center justify-center z-50">
          <div className="text-center">
            <div className="w-16 h-16 border-4 border-cyber-blue border-t-transparent rounded-full animate-spin mx-auto mb-4"></div>
            <p className="text-cyber-blue text-lg font-medium">Initializing 3D View</p>
            <p className="text-gray-500 text-sm mt-2">Loading CesiumJS...</p>
          </div>
        </div>
      )}
    </div>
  );
}
