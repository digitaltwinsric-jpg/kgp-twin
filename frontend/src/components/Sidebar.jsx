import React, { useState } from 'react';

const TABS = [
  { id: 'energy', label: 'Energy', icon: '⚡' },
  { id: 'flood', label: 'Flood', icon: '🌊' },
  { id: 'audit', label: 'Audit', icon: '🔗' }
];

/*
 * DATA FLOW — Master Control Storm Simulation:
 *
 * 1. User clicks "TRIGGER STORM SIMULATION" button
 * 2. Frontend sends POST /api/simulate/storm to FastAPI backend
 * 3. FastAPI creates flood alert payload and calls manager.broadcast()
 * 4. WebSocket pushes alert to ALL connected clients SIMULTANEOUSLY:
 *    - This React Web UI receives it via useWebSocket hook → renders 3D flood polygon on CesiumJS map
 *    - NVIDIA Omniverse Kit App receives it → spawns physics-enabled 3D water volume (PhysX collision)
 * 5. Both UIs update in real-time from the same event — the Digital Twin is synchronized
 */

export default function Sidebar({ alerts, auditValid, onVerifyChain, isDemoMode, demoStep }) {
  const [activeTab, setActiveTab] = useState('flood');
  const [stormTriggered, setStormTriggered] = useState(false);
  const [stormLoading, setStormLoading] = useState(false);

  // Send POST /api/simulate/storm to FastAPI backend
  const triggerStorm = async () => {
    setStormLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/simulate/storm', { method: 'POST' });
      const data = await res.json();
      setStormTriggered(true);
      setTimeout(() => setStormTriggered(false), 5000);
      console.log('[KGP-Twin] Storm triggered:', data);
    } catch (err) {
      console.error('[KGP-Twin] Storm trigger failed:', err);
    } finally {
      setStormLoading(false);
    }
  };

  return (
    <aside className="fixed left-0 top-16 bottom-0 w-80 z-40 sidebar-glass flex flex-col">
      {/* Master Control — Storm Trigger */}
      <div className="p-3 border-b border-cyber-border">
        <button
          onClick={triggerStorm}
          disabled={stormLoading}
          className={`w-full py-3 rounded-lg font-bold text-sm uppercase tracking-wider transition-all duration-300 ${
            stormTriggered
              ? 'bg-cyber-red/30 border-2 border-cyber-red text-cyber-red animate-pulse shadow-[0_0_30px_rgba(255,51,102,0.5)]'
              : 'bg-gradient-to-r from-cyber-red/20 to-cyber-yellow/20 border-2 border-cyber-red/60 text-cyber-red hover:border-cyber-red hover:shadow-[0_0_20px_rgba(255,51,102,0.3)] hover:scale-[1.02]'
          }`}
        >
          {stormLoading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="animate-spin">⚡</span> Initiating...
            </span>
          ) : stormTriggered ? (
            <span className="flex items-center justify-center gap-2">
              ⚠ STORM ACTIVE — 1.8m FLOOD
            </span>
          ) : (
            <span className="flex items-center justify-center gap-2">
              ⚡ Trigger Storm Simulation
            </span>
          )}
        </button>
        {stormTriggered && (
          <div className="mt-2 text-xs text-cyber-red/70 text-center animate-pulse">
            TechHall | Depth: 1.8m | Risk: 95% | Omniverse PhysX Active
          </div>
        )}
      </div>

      {/* Tab Navigation */}
      <div className="flex border-b border-cyber-border">
        {TABS.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={`flex-1 py-3 text-sm font-medium transition-all ${
              activeTab === tab.id
                ? 'text-cyber-blue border-b-2 border-cyber-blue bg-cyber-blue/10'
                : 'text-gray-400 hover:text-gray-200'
            }`}
          >
            <span className="mr-2">{tab.icon}</span>
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'energy' && (
          <EnergyTab alerts={alerts} isDemoMode={isDemoMode} demoStep={demoStep} />
        )}
        {activeTab === 'flood' && (
          <FloodTab alerts={alerts} isDemoMode={isDemoMode} demoStep={demoStep} />
        )}
        {activeTab === 'audit' && (
          <AuditTab auditValid={auditValid} onVerifyChain={onVerifyChain} />
        )}
      </div>

      {/* Demo Progress */}
      {isDemoMode && (
        <div className="p-4 border-t border-cyber-border">
          <div className="text-xs text-gray-400 mb-2">Demo Progress</div>
          <div className="h-2 bg-cyber-dark rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-cyber-blue to-cyber-purple transition-all duration-500"
              style={{ width: `${((demoStep + 1) / 3) * 100}%` }}
            ></div>
          </div>
          <div className="flex justify-between mt-2 text-xs text-gray-500">
            <span>0:00</span>
            <span>0:15</span>
            <span>0:30</span>
          </div>
        </div>
      )}
    </aside>
  );
}

function EnergyTab({ alerts, isDemoMode, demoStep }) {
  const energyAlerts = alerts.filter(a => a.type === 'energy_anomaly');
  const isAnomalyActive = isDemoMode ? demoStep >= 1 : energyAlerts.length > 0;

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-cyber-blue">Energy Monitoring</h3>
      
      {/* Status Card */}
      <div className={`stat-card ${isAnomalyActive ? 'border-cyber-red' : ''}`}>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">System Status</span>
          <span className={`font-semibold ${isAnomalyActive ? 'text-cyber-red' : 'text-cyber-green'}`}>
            {isAnomalyActive ? 'ANOMALY' : 'NORMAL'}
          </span>
        </div>
      </div>

      {/* Building Cards */}
      <div className="space-y-3">
        <BuildingCard 
          name="Ladies Hostel 1" 
          id="Building_A" 
          isAnomaly={isDemoMode ? demoStep >= 1 : false}
          load={isDemoMode && demoStep >= 1 ? '5000 kW' : '148 kW'}
        />
        <BuildingCard 
          name="Ladies Hostel 2" 
          id="Building_B" 
          isAnomaly={false}
          load="265 kW"
        />
        <BuildingCard 
          name="Technology Hall" 
          id="Building_C" 
          isAnomaly={false}
          load="402 kW"
        />
      </div>

      {/* Alert Log */}
      <div className="mt-6">
        <h4 className="text-sm font-medium text-gray-400 mb-3">Recent Alerts</h4>
        <div className="space-y-2 max-h-40 overflow-y-auto">
          {energyAlerts.length === 0 ? (
            <p className="text-xs text-gray-500">No anomalies detected</p>
          ) : (
            energyAlerts.slice(0, 5).map((alert, i) => (
              <div key={i} className="text-xs p-2 rounded bg-cyber-red/10 border border-cyber-red/30">
                <span className="text-cyber-red">ANOMALY</span> - {alert.building_id}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

function FloodTab({ alerts, isDemoMode, demoStep }) {
  const floodAlerts = alerts.filter(a => a.type === 'flood');
  const isFloodActive = isDemoMode ? demoStep >= 2 : floodAlerts.length > 0;
  const latestFlood = floodAlerts[0];

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-cyber-blue">Flood Monitoring</h3>
      
      {/* Risk Level */}
      <div className={`stat-card ${isFloodActive ? 'border-cyber-yellow' : ''}`}>
        <div className="text-center">
          <div className="text-4xl font-bold text-cyber-yellow glow-text">
            {isFloodActive ? '85%' : '0%'}
          </div>
          <div className="text-sm text-gray-400 mt-1">Risk Score</div>
        </div>
      </div>

      {/* Water Level */}
      <div className={`stat-card ${isFloodActive ? 'border-cyber-blue' : ''}`}>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Water Depth</span>
          <span className={`text-xl font-bold ${isFloodActive ? 'text-cyber-blue' : 'text-cyber-green'}`}>
            {isFloodActive ? '1.20 m' : '0.00 m'}
          </span>
        </div>
        {isFloodActive && (
          <div className="mt-2 h-2 bg-cyber-dark rounded-full overflow-hidden">
            <div className="h-full bg-cyber-blue animate-pulse" style={{ width: '60%' }}></div>
          </div>
        )}
      </div>

      {/* Rainfall */}
      <div className="stat-card">
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Rainfall Intensity</span>
          <span className={`font-bold ${isFloodActive ? 'text-cyber-yellow' : 'text-gray-300'}`}>
            {isFloodActive ? '320 mm/hr' : '42 mm/hr'}
          </span>
        </div>
      </div>

      {/* Affected Area */}
      <div className="mt-4">
        <h4 className="text-sm font-medium text-gray-400 mb-3">Alert Log</h4>
        <div className="space-y-2">
          {floodAlerts.length === 0 ? (
            <p className="text-xs text-gray-500">No flood alerts</p>
          ) : (
            floodAlerts.slice(0, 5).map((alert, i) => (
              <div key={i} className="text-xs p-2 rounded bg-cyber-blue/10 border border-cyber-blue/30">
                <span className="text-cyber-blue">FLOOD</span> - {alert.building_id}
                {alert.depth && ` (${alert.depth.toFixed(2)}m)`}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}

function AuditTab({ auditValid, onVerifyChain }) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-cyber-blue">Merkle Audit Chain</h3>
      
      {/* Chain Status */}
      <div className={`stat-card ${auditValid === true ? 'border-cyber-green' : auditValid === false ? 'border-cyber-red' : ''}`}>
        <div className="flex items-center justify-between">
          <span className="text-gray-400">Chain Integrity</span>
          <div className="flex items-center gap-2">
            <div className={`w-3 h-3 rounded-full ${
              auditValid === true ? 'bg-cyber-green' : 
              auditValid === false ? 'bg-cyber-red' : 'bg-gray-500'
            }`}></div>
            <span className={`font-semibold ${
              auditValid === true ? 'text-cyber-green' : 
              auditValid === false ? 'text-cyber-red' : 'text-gray-400'
            }`}>
              {auditValid === true ? 'VALID' : auditValid === false ? 'TAMPERED' : 'UNKNOWN'}
            </span>
          </div>
        </div>
      </div>

      {/* Verify Button */}
      <button
        onClick={onVerifyChain}
        className="cyber-button w-full py-3"
      >
        Verify Chain
      </button>

      {/* Info */}
      <div className="text-xs text-gray-500 space-y-2 mt-4">
        <p>The Merkle audit chain ensures data integrity by linking each sensor reading to the previous one using SHA-256 hashes.</p>
        <p>Any tampering with historical data will be detected during verification.</p>
      </div>

      {/* Hash Visualization */}
      <div className="mt-6 space-y-2">
        <h4 className="text-sm font-medium text-gray-400">Chain Structure</h4>
        <div className="font-mono text-xs space-y-1">
          <div className="p-2 rounded bg-cyber-dark border border-cyber-border">
            <span className="text-gray-500">Genesis</span>
          </div>
          <div className="text-center text-cyber-blue">↓</div>
          <div className="p-2 rounded bg-cyber-dark border border-cyber-border">
            <span className="text-cyber-green">Entry #1</span>
            <span className="text-gray-500 ml-2">→ sha256(...)</span>
          </div>
          <div className="text-center text-cyber-blue">↓</div>
          <div className="p-2 rounded bg-cyber-dark border border-cyber-border">
            <span className="text-cyber-green">Entry #2</span>
            <span className="text-gray-500 ml-2">→ sha256(...)</span>
          </div>
        </div>
      </div>
    </div>
  );
}

function BuildingCard({ name, id, isAnomaly, load }) {
  return (
    <div className={`stat-card ${isAnomaly ? 'border-cyber-red bg-cyber-red/5' : ''}`}>
      <div className="flex items-center justify-between">
        <div>
          <div className="font-medium text-sm">{name}</div>
          <div className="text-xs text-gray-500">{id}</div>
        </div>
        <div className="text-right">
          <div className={`font-bold ${isAnomaly ? 'text-cyber-red' : 'text-cyber-green'}`}>
            {load}
          </div>
          {isAnomaly && (
            <div className="text-xs text-cyber-red animate-pulse">ANOMALY</div>
          )}
        </div>
      </div>
    </div>
  );
}
