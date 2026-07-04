"""
KGP-Twin FastAPI Backend
Digital Twin Prototype - Sensor Ingestion, Merkle Audit Chain & Alert Broadcasting

Run: uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import hashlib
import json
import asyncio
from datetime import datetime
from typing import List, Optional

from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.orm import DeclarativeBase, sessionmaker


class Base(DeclarativeBase):
    pass

# =============================================================================
# Configuration
# =============================================================================

DATABASE_URL = "sqlite:///kgp_twin.db"
ALERT_RISK_THRESHOLD = 0.6

# =============================================================================
# Database Setup
# =============================================================================

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Reading(Base):
    __tablename__ = "readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String, index=True, nullable=False)
    type = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    prediction = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class AuditEntry(Base):
    __tablename__ = "audit_chain"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    sensor_id = Column(String, nullable=False)
    metric = Column(String, nullable=False)
    value = Column(Float, nullable=False)
    entry_hash = Column(String, nullable=False)
    prev_hash = Column(String, nullable=True)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False)
    building_id = Column(String, nullable=False)
    risk = Column(Float, nullable=True)
    depth = Column(Float, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


# =============================================================================
# Predictive Maintenance (Digital Thread)
# =============================================================================

class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    building_id = Column(String, nullable=False)
    operational_hours = Column(Float, default=0.0)
    health_status = Column(String, default="Operational")
    last_maintenance = Column(DateTime, nullable=True)


# Pre-populate 3 water pumps on first run
WATER_PUMPS = [
    {"name": "Main Pump", "type": "water_pump", "building_id": "TechHall", "operational_hours": 0.0},
    {"name": "Hostel Pump A", "type": "water_pump", "building_id": "Building_A", "operational_hours": 0.0},
    {"name": "Hostel Pump B", "type": "water_pump", "building_id": "Building_B", "operational_hours": 0.0},
]


Base.metadata.create_all(bind=engine)

# =============================================================================
# Pydantic Models
# =============================================================================


class IngestPayload(BaseModel):
    sensor_id: str = Field(..., example="sensor_hall6_01")
    type: str = Field(..., example="flood")
    value: float = Field(..., example=0.45)
    prediction: Optional[dict] = Field(None, example={
        "risk_score": 0.85,
        "depth": 0.72,
        "building_id": "Hall_6"
    })


class IngestResponse(BaseModel):
    status: str
    reading_id: int
    audit_hash: str


class AuditVerifyResponse(BaseModel):
    valid: bool
    entries_checked: int
    error: Optional[str] = None


class AlertResponse(BaseModel):
    id: int
    type: str
    building_id: str
    risk: Optional[float]
    depth: Optional[float]
    timestamp: datetime

    class Config:
        from_attributes = True


class AssetResponse(BaseModel):
    id: int
    name: str
    type: str
    building_id: str
    operational_hours: float
    health_status: str

    class Config:
        from_attributes = True

# =============================================================================
# WebSocket Connection Manager
# =============================================================================


class ConnectionManager:
    """Manages WebSocket connections for alert broadcasting."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        try:
            if websocket in self.active_connections:
                self.active_connections.remove(websocket)
        except Exception:
            pass

    async def broadcast(self, message: dict):
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except WebSocketDisconnect:
                disconnected.append(connection)
            except Exception:
                disconnected.append(connection)
        for conn in disconnected:
            self.active_connections.remove(conn)


manager = ConnectionManager()

# =============================================================================
# FastAPI App
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database and start background tasks on startup."""
    Base.metadata.create_all(bind=engine)
    print("KGP-Twin Backend started")
    print(f"Database: {DATABASE_URL}")
    print(f"Alert threshold: risk_score > {ALERT_RISK_THRESHOLD}")

    _init_assets()
    asyncio.create_task(_predictive_maintenance_loop())
    print("[OK] Predictive Maintenance background task started")

    yield

    print("KGP-Twin Backend shutting down")


app = FastAPI(
    title="KGP-Twin Backend",
    description="Digital Twin Prototype - Sensor Ingestion, Merkle Audit Chain & Alerts",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register AI Assistant router
try:
    from routers.ai_assistant import router as ai_router
    app.include_router(ai_router)
    print("[OK] AI Assistant router loaded")
except Exception as e:
    print(f"[WARN] AI Assistant router not loaded: {e}")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# =============================================================================
# Hash Utilities
# =============================================================================


def compute_hash(sensor_id: str, metric: str, value: float, prev_hash: str) -> str:
    """Compute SHA-256 hash for audit chain entry."""
    payload = f"{sensor_id}:{metric}:{value}:{prev_hash}"
    return hashlib.sha256(payload.encode()).hexdigest()


def get_last_audit_hash(db) -> str:
    """Get the hash of the most recent audit entry."""
    last_entry = db.query(AuditEntry).order_by(AuditEntry.id.desc()).first()
    return last_entry.entry_hash if last_entry else "GENESIS"


# =============================================================================
# Routes
# =============================================================================


@app.get("/")
def root():
    return {
        "service": "KGP-Twin Backend",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "ingest": "POST /ingest",
            "audit_verify": "GET /audit/verify",
            "alerts": "GET /alerts",
            "websocket": "WS /ws/alerts"
        }
    }


@app.post("/ingest", response_model=IngestResponse)
async def ingest_reading(payload: IngestPayload):
    """
    Ingest a sensor reading, create audit chain entry, and trigger alerts if needed.
    """
    db = SessionLocal()
    try:
        # 1. Save the reading
        reading = Reading(
            sensor_id=payload.sensor_id,
            type=payload.type,
            value=payload.value,
            prediction=json.dumps(payload.prediction) if payload.prediction else None,
            timestamp=datetime.utcnow()
        )
        db.add(reading)
        db.commit()
        db.refresh(reading)

        # 2. Create audit chain entry with hash
        prev_hash = get_last_audit_hash(db)
        entry_hash = compute_hash(
            payload.sensor_id,
            payload.type,
            payload.value,
            prev_hash
        )

        audit_entry = AuditEntry(
            timestamp=datetime.utcnow(),
            sensor_id=payload.sensor_id,
            metric=payload.type,
            value=payload.value,
            entry_hash=entry_hash,
            prev_hash=prev_hash
        )
        db.add(audit_entry)
        db.commit()

        # 3. Broadcast ALL sensor data to WebSocket clients (React + Omniverse)
        #    so both UIs stay synchronized with live readings
        await manager.broadcast({
            "type": "sensor_data",
            "sensor_id": payload.sensor_id,
            "sensor_type": payload.type,
            "value": payload.value,
            "prediction": payload.prediction,
            "timestamp": datetime.utcnow().isoformat()
        })

        # 4. Check alert conditions
        if payload.prediction:
            alert_created = await check_and_create_alert(db, payload, manager)
            if alert_created:
                db.commit()

        return IngestResponse(
            status="ingested",
            reading_id=reading.id,
            audit_hash=entry_hash
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


async def check_and_create_alert(db, payload: IngestPayload, ws_manager: ConnectionManager) -> bool:
    """Check if prediction warrants an alert and create/broadcast if so."""
    pred = payload.prediction
    if not pred:
        return False

    alert_type = None
    building_id = pred.get("building_id", "unknown")
    risk = None
    depth = None

    # Flood alert: risk_score > threshold
    if payload.type == "flood" and "risk_score" in pred:
        risk_score = pred["risk_score"]
        if risk_score > ALERT_RISK_THRESHOLD:
            alert_type = "flood"
            risk = risk_score
            depth = pred.get("depth", 0.0)

    # Energy alert: is_anomaly flag
    elif payload.type == "energy" and pred.get("is_anomaly", False):
        alert_type = "energy_anomaly"
        risk = pred.get("anomaly_score", 1.0)

    if alert_type:
        alert = Alert(
            type=alert_type,
            building_id=building_id,
            risk=risk,
            depth=depth,
            timestamp=datetime.utcnow()
        )
        db.add(alert)
        db.flush()

        # Broadcast via WebSocket
        await ws_manager.broadcast({
            "type": alert_type,
            "building_id": building_id,
            "risk": risk,
            "depth": depth,
            "timestamp": alert.timestamp.isoformat(),
            "alert_id": alert.id
        })
        return True

    return False


@app.get("/audit/verify", response_model=AuditVerifyResponse)
def verify_audit_chain():
    """
    Verify the integrity of the entire Merkle audit chain.
    Returns valid=True if all hashes link correctly.
    """
    db = SessionLocal()
    try:
        entries = db.query(AuditEntry).order_by(AuditEntry.id.asc()).all()

        if not entries:
            return AuditVerifyResponse(valid=True, entries_checked=0)

        prev_hash = "GENESIS"
        for entry in entries:
            # Recompute hash
            expected_hash = compute_hash(
                entry.sensor_id,
                entry.metric,
                entry.value,
                prev_hash
            )
            if entry.entry_hash != expected_hash:
                return AuditVerifyResponse(
                    valid=False,
                    entries_checked=entries.index(entry) + 1,
                    error=f"Hash mismatch at entry {entry.id}: expected {expected_hash}, got {entry.entry_hash}"
                )
            if entry.prev_hash != prev_hash:
                return AuditVerifyResponse(
                    valid=False,
                    entries_checked=entries.index(entry) + 1,
                    error=f"Prev_hash mismatch at entry {entry.id}"
                )
            prev_hash = entry.entry_hash

        return AuditVerifyResponse(valid=True, entries_checked=len(entries))
    finally:
        db.close()


@app.get("/alerts", response_model=List[AlertResponse])
def get_alerts(limit: int = 50):
    """Retrieve recent alerts."""
    db = SessionLocal()
    try:
        alerts = db.query(Alert).order_by(Alert.id.desc()).limit(limit).all()
        return alerts
    finally:
        db.close()


# =============================================================================
# Predictive Maintenance Endpoints
# =============================================================================


@app.get("/assets", response_model=List[AssetResponse])
def get_assets():
    """Retrieve all tracked assets (pumps, HVAC, etc.)."""
    db = SessionLocal()
    try:
        assets = db.query(Asset).order_by(Asset.id.asc()).all()
        return assets
    finally:
        db.close()


@app.get("/assets/maintenance", response_model=List[AssetResponse])
def get_maintenance_required():
    """Retrieve all assets requiring maintenance."""
    db = SessionLocal()
    try:
        assets = db.query(Asset).filter(
            Asset.health_status == "Maintenance Required"
        ).all()
        return assets
    finally:
        db.close()


@app.get("/readings")
def get_readings(limit: int = 100):
    """Retrieve recent sensor readings."""
    db = SessionLocal()
    try:
        readings = db.query(Reading).order_by(Reading.id.desc()).limit(limit).all()
        return [
            {
                "id": r.id,
                "sensor_id": r.sensor_id,
                "type": r.type,
                "value": r.value,
                "prediction": json.loads(r.prediction) if r.prediction else None,
                "timestamp": r.timestamp.isoformat()
            }
            for r in readings
        ]
    finally:
        db.close()


@app.get("/audit")
def get_audit_entries(limit: int = 100):
    """Retrieve recent audit chain entries."""
    db = SessionLocal()
    try:
        entries = db.query(AuditEntry).order_by(AuditEntry.id.desc()).limit(limit).all()
        return [
            {
                "id": e.id,
                "timestamp": e.timestamp.isoformat(),
                "sensor_id": e.sensor_id,
                "metric": e.metric,
                "value": e.value,
                "entry_hash": e.entry_hash,
                "prev_hash": e.prev_hash
            }
            for e in entries
        ]
    finally:
        db.close()


# =============================================================================
# Master Control: Storm Simulation Trigger
# =============================================================================


@app.post("/api/simulate/storm")
async def simulate_storm():
    """
    Master Control endpoint — triggers a full Digital Twin storm simulation.

    DATA FLOW:
    1. Web UI (React) sends POST /api/simulate/storm
    2. FastAPI creates the flood alert payload
    3. FastAPI calls manager.broadcast() to push to ALL WebSocket clients
    4. WebSocket clients receive the alert SIMULTANEOUSLY:
       - React UI: renders flood polygon on CesiumJS 3D map
       - Omniverse Kit App: spawns 3D physics water with PhysX collision
    This creates a real-time synchronized Digital Twin across all clients.
    """
    # Create the flood alert payload matching the ML model output schema
    payload = {
        "type": "flood",
        "building_id": "TechHall",
        "depth": 1.8,
        "risk": 0.95,
        "timestamp": datetime.utcnow().isoformat(),
        "alert_id": 0,
        "source": "master_control"
    }

    # Persist the alert in the database
    db = SessionLocal()
    try:
        alert = Alert(
            type=payload["type"],
            building_id=payload["building_id"],
            risk=payload["risk"],
            depth=payload["depth"],
            timestamp=datetime.utcnow()
        )
        db.add(alert)
        db.commit()
        db.refresh(alert)
        payload["alert_id"] = alert.id
    finally:
        db.close()

    # Broadcast to ALL connected WebSocket clients simultaneously
    # Both the React Web UI and the Omniverse Kit App receive this at the same time
    await manager.broadcast(payload)

    return {
        "status": "storm_triggered",
        "payload": payload,
        "ws_clients_notified": len(manager.active_connections)
    }


@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    """
    WebSocket endpoint for real-time alert broadcasting.
    Connect to receive live alerts when risk thresholds are exceeded.
    """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, wait for client messages (ping/pong)
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)


def _init_assets():
    """Pre-populate assets table with water pumps if empty."""
    db = SessionLocal()
    try:
        existing = db.query(Asset).count()
        if existing == 0:
            for pump in WATER_PUMPS:
                asset = Asset(
                    name=pump["name"],
                    type=pump["type"],
                    building_id=pump["building_id"],
                    operational_hours=pump["operational_hours"],
                    health_status="Operational"
                )
                db.add(asset)
            db.commit()
            print(f"[OK] Initialized {len(WATER_PUMPS)} water pump assets")
        else:
            print(f"[OK] {existing} assets already in database")
    finally:
        db.close()


# =============================================================================
# Predictive Maintenance Background Task
# =============================================================================

async def _predictive_maintenance_loop():
    """
    Background task that runs every 5 seconds.
    Queries latest water flow sensor data and increments pump operational hours.
    Broadcasts maintenance alerts when threshold is crossed.
    """
    await asyncio.sleep(5)  # Wait for app to fully start

    while True:
        try:
            db = SessionLocal()
            try:
                # Get all water pumps
                pumps = db.query(Asset).filter(Asset.type == "water_pump").all()

                for pump in pumps:
                    # Find latest water flow reading for this pump's building
                    latest_flow = db.query(Reading).filter(
                        Reading.type == "flood",
                        Reading.sensor_id == "rain_gauge_01"
                    ).order_by(Reading.id.desc()).first()

                    # If there's water flow activity, increment operational hours
                    if latest_flow and latest_flow.value > 0:
                        pump.operational_hours += 0.001

                        # Check if maintenance threshold crossed
                        if (pump.operational_hours > 5000 and
                                pump.health_status != "Maintenance Required"):
                            pump.health_status = "Maintenance Required"
                            db.commit()

                            # Broadcast maintenance alert via WebSocket
                            alert_payload = {
                                "type": "maintenance",
                                "asset_name": pump.name,
                                "building_id": pump.building_id,
                                "status": "Maintenance Required",
                                "operational_hours": round(pump.operational_hours, 1),
                                "timestamp": datetime.utcnow().isoformat()
                            }
                            await manager.broadcast(alert_payload)
                            print(f"[MAINTENANCE] {pump.name} ({pump.building_id}): "
                                  f"{pump.operational_hours:.1f}h -> Maintenance Required!")
                        else:
                            db.commit()

            finally:
                db.close()

        except Exception as e:
            print(f"[MAINTENANCE] Background task error: {e}")

        await asyncio.sleep(5)  # Run every 5 seconds
