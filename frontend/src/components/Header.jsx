import React from 'react';

export default function Header({ isDemoMode, onToggleDemo, wsConnected }) {
  return (
    <header className="fixed top-0 left-0 right-0 h-16 z-50 sidebar-glass flex items-center justify-between px-6">
      {/* Logo */}
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-cyber-blue to-cyber-purple flex items-center justify-center">
          <span className="text-xl font-bold text-white">K</span>
        </div>
        <div>
          <h1 className="text-lg font-bold text-cyber-blue glow-text">KGP-TWIN</h1>
          <p className="text-xs text-gray-400">Digital Twin Dashboard</p>
        </div>
      </div>

      {/* Status Indicators */}
      <div className="flex items-center gap-6">
        {/* Connection Status */}
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${wsConnected ? 'bg-cyber-green animate-pulse' : 'bg-cyber-red'}`}></div>
          <span className="text-sm text-gray-300">
            {wsConnected ? 'LIVE' : 'DISCONNECTED'}
          </span>
        </div>

        {/* Demo Toggle */}
        <button
          onClick={onToggleDemo}
          className={`cyber-button ${isDemoMode ? 'cyber-button-active' : ''}`}
        >
          {isDemoMode ? (
            <span className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-cyber-yellow animate-pulse"></span>
              Demo Playback
            </span>
          ) : (
            'Demo Playback'
          )}
        </button>
      </div>
    </header>
  );
}
