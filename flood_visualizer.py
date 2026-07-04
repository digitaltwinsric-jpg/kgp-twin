"""
KGP-Twin 3D Flood Visualizer
Standalone visualization that connects to FastAPI WebSocket.
No Omniverse required - uses Three.js via Python's webbrowser.

Usage:
1. Start backend: uvicorn main:app --reload
2. Run this: python flood_visualizer.py
3. Browser opens with 3D flood visualization
"""

import json
import threading
import webbrowser
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler

try:
    import websocket
except ImportError:
    import subprocess
    subprocess.check_call(["pip", "install", "websocket-client"])
    import websocket

# HTML/JS visualization embedded
VISUALIZATION_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>KGP-Twin 3D Flood Simulation</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            background: #0a0e17; 
            font-family: 'Segoe UI', sans-serif;
            overflow: hidden;
        }
        #canvas-container { 
            width: 100vw; 
            height: 100vh; 
            position: relative;
        }
        #hud {
            position: absolute;
            top: 20px;
            left: 20px;
            background: rgba(17, 24, 39, 0.9);
            border: 1px solid #00d4ff;
            border-radius: 10px;
            padding: 20px;
            color: white;
            z-index: 100;
            min-width: 300px;
        }
        #hud h2 { 
            color: #00d4ff; 
            margin-bottom: 15px;
            font-size: 18px;
            text-shadow: 0 0 10px #00d4ff;
        }
        .status-row {
            display: flex;
            justify-content: space-between;
            margin: 8px 0;
            padding: 5px 0;
            border-bottom: 1px solid rgba(0,212,255,0.2);
        }
        .status-label { color: #888; }
        .status-value { color: #00ff88; font-weight: bold; }
        .status-value.warning { color: #ffcc00; }
        .status-value.danger { color: #ff3366; }
        #log {
            margin-top: 15px;
            padding: 10px;
            background: rgba(0,0,0,0.5);
            border-radius: 5px;
            max-height: 150px;
            overflow-y: auto;
            font-family: monospace;
            font-size: 12px;
        }
        .log-entry { margin: 3px 0; }
        .log-flood { color: #00d4ff; }
        .log-error { color: #ff3366; }
        .log-info { color: #00ff88; }
        #status-indicator {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 8px;
        }
        .connected { background: #00ff88; box-shadow: 0 0 10px #00ff88; }
        .disconnected { background: #ff3366; }
    </style>
</head>
<body>
    <div id="canvas-container"></div>
    <div id="hud">
        <h2>KGP-Twin Flood Simulation</h2>
        <div class="status-row">
            <span class="status-label">Connection:</span>
            <span class="status-value" id="ws-status">
                <span id="status-indicator" class="disconnected"></span>
                Connecting...
            </span>
        </div>
        <div class="status-row">
            <span class="status-label">Active Floods:</span>
            <span class="status-value" id="flood-count">0</span>
        </div>
        <div class="status-row">
            <span class="status-label">Max Depth:</span>
            <span class="status-value" id="max-depth">0.00 m</span>
        </div>
        <div class="status-row">
            <span class="status-label">Risk Level:</span>
            <span class="status-value" id="risk-level">0%</span>
        </div>
        <div id="log">
            <div class="log-entry log-info">System initialized</div>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script>
        // Three.js setup
        let scene, camera, renderer, buildings = [], floods = [];
        let maxDepth = 0, maxRisk = 0;
        
        function init() {
            // Scene
            scene = new THREE.Scene();
            scene.background = new THREE.Color(0x0a0e17);
            scene.fog = new THREE.Fog(0x0a0e17, 50, 200);
            
            // Camera
            camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
            camera.position.set(30, 25, 30);
            camera.lookAt(0, 0, 0);
            
            // Renderer
            renderer = new THREE.WebGLRenderer({ antialias: true });
            renderer.setSize(window.innerWidth, window.innerHeight);
            renderer.shadowMap.enabled = true;
            document.getElementById('canvas-container').appendChild(renderer.domElement);
            
            // Lights
            const ambientLight = new THREE.AmbientLight(0x404040, 0.5);
            scene.add(ambientLight);
            
            const directionalLight = new THREE.DirectionalLight(0xffffff, 1);
            directionalLight.position.set(10, 20, 10);
            directionalLight.castShadow = true;
            scene.add(directionalLight);
            
            // Ground plane (terrain)
            const groundGeo = new THREE.PlaneGeometry(60, 60, 32, 32);
            const groundMat = new THREE.MeshStandardMaterial({ 
                color: 0x1a3d1a,
                wireframe: false,
                flatShading: true
            });
            const ground = new THREE.Mesh(groundGeo, groundMat);
            ground.rotation.x = -Math.PI / 2;
            ground.receiveShadow = true;
            scene.add(ground);
            
            // Grid
            const gridHelper = new THREE.GridHelper(60, 30, 0x00d4ff, 0x1e3a5f);
            scene.add(gridHelper);
            
            // Buildings
            createBuildings();
            
            // Connect WebSocket
            connectWebSocket();
            
            // Animate
            animate();
        }
        
        function createBuildings() {
            const buildingData = [
                { id: 'Building_A', name: 'Ladies Hostel 1', x: -12, z: 8, w: 6, h: 5, d: 6 },
                { id: 'Building_B', name: 'Ladies Hostel 2', x: 8, z: 10, w: 7, h: 6, d: 7 },
                { id: 'Building_C', name: 'Technology Hall', x: 0, z: -8, w: 8, h: 7, d: 8 }
            ];
            
            buildingData.forEach(b => {
                const geometry = new THREE.BoxGeometry(b.w, b.h, b.d);
                const material = new THREE.MeshStandardMaterial({ 
                    color: 0x00ff88,
                    transparent: true,
                    opacity: 0.8
                });
                const mesh = new THREE.Mesh(geometry, material);
                mesh.position.set(b.x, b.h / 2, b.z);
                mesh.castShadow = true;
                mesh.receiveShadow = true;
                mesh.userData = { id: b.id, name: b.name, originalColor: 0x00ff88 };
                scene.add(mesh);
                buildings.push(mesh);
            });
        }
        
        function createFlood(buildingId, depth) {
            // Remove existing flood for this building
            floods = floods.filter(f => {
                if (f.userData.buildingId === buildingId) {
                    scene.remove(f);
                    return false;
                }
                return true;
            });
            
            // Find building position
            const building = buildings.find(b => b.userData.id === buildingId);
            if (!building) return;
            
            // Create water volume
            const waterHeight = Math.min(depth * 3, 15);
            const geometry = new THREE.BoxGeometry(8, waterHeight, 8);
            const material = new THREE.MeshStandardMaterial({ 
                color: 0x0088ff,
                transparent: true,
                opacity: 0.5,
                wireframe: false
            });
            const water = new THREE.Mesh(geometry, material);
            water.position.copy(building.position);
            water.position.y = waterHeight / 2;
            water.userData = { buildingId: buildingId, targetHeight: waterHeight, currentHeight: 0 };
            scene.add(water);
            floods.push(water);
            
            // Change building color to indicate flood
            building.material.color.setHex(0xffaa00);
            
            // Add particles
            createWaterParticles(building.position, waterHeight);
        }
        
        function createWaterParticles(position, height) {
            const particleCount = 50;
            const geometry = new THREE.BufferGeometry();
            const positions = new Float32Array(particleCount * 3);
            
            for (let i = 0; i < particleCount * 3; i += 3) {
                positions[i] = position.x + (Math.random() - 0.5) * 10;
                positions[i + 1] = Math.random() * height;
                positions[i + 2] = position.z + (Math.random() - 0.5) * 10;
            }
            
            geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
            
            const material = new THREE.PointsMaterial({ 
                color: 0x00aaff, 
                size: 0.3,
                transparent: true,
                opacity: 0.7
            });
            
            const particles = new THREE.Points(geometry, material);
            particles.userData.isParticle = true;
            scene.add(particles);
        }
        
        function connectWebSocket() {
            const ws = new WebSocket('ws://localhost:8000/ws/alerts');
            
            ws.onopen = () => {
                document.getElementById('status-indicator').className = 'connected';
                document.getElementById('ws-status').innerHTML = '<span id="status-indicator" class="connected"></span>Connected';
                addLog('Connected to KGP-Twin backend', 'info');
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                handleAlert(data);
            };
            
            ws.onerror = (error) => {
                addLog('WebSocket error', 'error');
            };
            
            ws.onclose = () => {
                document.getElementById('status-indicator').className = 'disconnected';
                document.getElementById('ws-status').innerHTML = '<span id="status-indicator" class="disconnected"></span>Disconnected';
                addLog('Disconnected from backend', 'error');
                setTimeout(connectWebSocket, 3000);
            };
        }
        
        function handleAlert(data) {
            if (data.type === 'flood') {
                const depth = data.depth || 1.0;
                const risk = (data.risk || 0) * 100;
                
                createFlood(data.building_id, depth);
                
                // Update stats
                document.getElementById('flood-count').textContent = floods.length;
                document.getElementById('max-depth').textContent = depth.toFixed(2) + ' m';
                document.getElementById('risk-level').textContent = risk.toFixed(0) + '%';
                
                // Update risk color
                const riskEl = document.getElementById('risk-level');
                riskEl.className = 'status-value ' + (risk > 70 ? 'danger' : risk > 40 ? 'warning' : '');
                
                addLog(`FLOOD: ${data.building_id} | Depth: ${depth}m | Risk: ${risk}%`, 'flood');
            }
        }
        
        function addLog(message, type) {
            const log = document.getElementById('log');
            const entry = document.createElement('div');
            entry.className = 'log-entry log-' + type;
            entry.textContent = '[' + new Date().toLocaleTimeString() + '] ' + message;
            log.insertBefore(entry, log.firstChild);
            
            // Keep only last 20 entries
            while (log.children.length > 20) {
                log.removeChild(log.lastChild);
            }
        }
        
        function animate() {
            requestAnimationFrame(animate);
            
            // Animate water rising
            floods.forEach(water => {
                if (water.currentHeight < water.targetHeight) {
                    water.currentHeight += 0.05;
                    water.scale.y = water.currentHeight / water.targetHeight;
                    water.position.y = water.currentHeight / 2;
                }
            });
            
            // Rotate camera slowly
            const time = Date.now() * 0.0001;
            camera.position.x = Math.sin(time) * 35;
            camera.position.z = Math.cos(time) * 35;
            camera.lookAt(0, 0, 0);
            
            renderer.render(scene, camera);
        }
        
        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });
        
        init();
    </script>
</body>
</html>
"""

def serve_visualization():
    """Serve the visualization HTML on a local port."""
    port = 8888
    
    class Handler(SimpleHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(VISUALIZATION_HTML.encode())
    
    server = HTTPServer(('localhost', port), Handler)
    print(f"[KGP-Twin] Visualization server running at http://localhost:{port}")
    webbrowser.open(f'http://localhost:{port}')
    server.serve_forever()

def main():
    print("=" * 60)
    print("  KGP-Twin 3D Flood Visualizer")
    print("=" * 60)
    print("\nStarting visualization server...")
    
    # Start HTTP server in background
    server_thread = threading.Thread(target=serve_visualization, daemon=True)
    server_thread.start()
    
    print("\nVisualization is running!")
    print("Open http://localhost:8888 in your browser")
    print("\nPress Ctrl+C to stop\n")

if __name__ == "__main__":
    main()
