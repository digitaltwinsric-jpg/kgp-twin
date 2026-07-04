"""
KGP-Twin AI Assistant Router
RAG-powered conversational interface for querying the Digital Twin.

Uses OpenAI function calling with a custom tool that queries the live
FastAPI backend to provide real-time answers about energy, flood risk,
and building status.
"""

import os
import json
import requests
from typing import Optional, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

# OpenAI imports
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False

router = APIRouter(prefix="/api/ai", tags=["AI Assistant"])

# =============================================================================
# Configuration
# =============================================================================

BACKEND_URL = "http://localhost:8000"
OPENAI_MODEL = "gpt-4o-mini"
_openai_client = None

SYSTEM_PROMPT = """You are the KGP-Twin AI Assistant for IIT Kharagpur's Digital Twin.

You analyze live IoT sensor data to help estate managers make decisions.

RULES:
- If a room's energy use is > 2000 kW, blame the HVAC system and recommend inspection.
- If flood risk > 0.8, recommend immediate evacuation of affected buildings.
- If flood risk > 0.5, recommend monitoring and preparedness.
- Always cite specific sensor readings and building IDs in your answers.
- Keep answers concise and actionable (2-4 sentences max).
- Use the query_kgp_database tool to get real data before answering.

BUILDINGS:
- Building_A: Ladies Hostel 1 (smart_meter_A)
- Building_B: Ladies Hostel 2 (smart_meter_B)
- Building_C / TechHall: Technology Hall (smart_meter_C)
- Hall_6: Hall 6
- Campus: Main campus area
"""

# =============================================================================
# Tool: Query KGP Database
# =============================================================================


def query_kgp_database(query: str) -> str:
    """Fetch live sensor data from the KGP-Twin backend for a building or sensor type."""
    try:
        resp = requests.get(f"{BACKEND_URL}/readings?limit=50", timeout=5)
        if resp.status_code != 200:
            return f"Error fetching data: HTTP {resp.status_code}"

        readings = resp.json()
        if not readings:
            return "No sensor readings available. The simulator may not be running."

        query_lower = query.lower()
        relevant = []

        for r in readings:
            sensor_id = r.get("sensor_id", "").lower()
            sensor_type = r.get("type", "").lower()
            pred = r.get("prediction") or {}

            if any(t in query_lower for t in ["techhall", "tech hall", "building_c", "smart_meter_c"]):
                if "smart_meter_c" in sensor_id or "building_c" in str(pred.get("building_id", "")):
                    relevant.append(r)
            elif any(t in query_lower for t in ["hostel 1", "hostel1", "building_a", "ladies hostel 1"]):
                if "smart_meter_a" in sensor_id or "building_a" in str(pred.get("building_id", "")):
                    relevant.append(r)
            elif any(t in query_lower for t in ["hostel 2", "hostel2", "building_b", "ladies hostel 2"]):
                if "smart_meter_b" in sensor_id or "building_b" in str(pred.get("building_id", "")):
                    relevant.append(r)
            elif any(t in query_lower for t in ["flood", "rain", "water", "rainfall"]):
                if sensor_type == "flood" or "rain" in sensor_id:
                    relevant.append(r)
            elif any(t in query_lower for t in ["energy", "power", "electricity", "kw"]):
                if sensor_type == "energy":
                    relevant.append(r)
            elif any(t in query_lower for t in ["campus", "all", "everything", "status"]):
                relevant.append(r)

        if not relevant:
            relevant = readings[:5]

        lines = []
        for r in relevant[:10]:
            pred = r.get("prediction") or {}
            sensor = r.get("sensor_id", "?")
            stype = r.get("type", "?")
            value = r.get("value", 0)
            ts = r.get("timestamp", "?")

            line = f"- {sensor} ({stype}): {value}"
            if stype == "flood" and pred:
                line += f" | risk={pred.get('risk_score', 0):.2f} depth={pred.get('depth', 0):.2f}m"
            elif stype == "energy" and pred:
                line += f" kW | predicted={pred.get('predicted_load', 0)} anomaly={pred.get('is_anomaly', False)}"
            line += f" [{ts}]"
            lines.append(line)

        return "\n".join(lines) if lines else "No matching data found."

    except requests.exceptions.ConnectionError:
        return "Backend not reachable. Is uvicorn running on port 8000?"
    except Exception as e:
        return f"Error: {str(e)}"


def query_kgp_alerts() -> str:
    """Fetch recent alerts from the KGP-Twin system."""
    try:
        resp = requests.get(f"{BACKEND_URL}/alerts?limit=10", timeout=5)
        if resp.status_code != 200:
            return f"Error: HTTP {resp.status_code}"

        alerts = resp.json()
        if not alerts:
            return "No recent alerts. System operating normally."

        lines = []
        for a in alerts:
            atype = a.get("type", "?")
            bid = a.get("building_id", "?")
            risk = a.get("risk", 0)
            depth = a.get("depth", 0)
            ts = a.get("timestamp", "?")

            if atype == "flood":
                lines.append(f"- FLOOD: {bid} | risk={risk:.0%} depth={depth}m [{ts}]")
            elif atype == "energy_anomaly":
                lines.append(f"- ENERGY ANOMALY: {bid} | risk={risk:.0%} [{ts}]")

        return "\n".join(lines)
    except requests.exceptions.ConnectionError:
        return "Backend not reachable."
    except Exception as e:
        return f"Error: {str(e)}"


# =============================================================================
# Tool definitions for OpenAI function calling
# =============================================================================

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "query_kgp_database",
            "description": "Query live IoT sensor data for a specific building or sensor type. Returns energy usage, flood readings, and ML predictions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Building name or sensor type to query, e.g. 'TechHall energy usage' or 'flood risk for Campus'"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_kgp_alerts",
            "description": "Get the latest alerts from the KGP-Twin system including flood alerts and energy anomalies.",
            "parameters": {"type": "object", "properties": {}}
        }
    }
]

TOOL_MAP = {
    "query_kgp_database": query_kgp_database,
    "query_kgp_alerts": query_kgp_alerts,
}


# =============================================================================
# API Models
# =============================================================================


class AskRequest(BaseModel):
    question: str


class AskResponse(BaseModel):
    answer: str
    tools_used: list = []


# =============================================================================
# Endpoints
# =============================================================================


@router.post("/ask", response_model=AskResponse)
async def ask_assistant(req: AskRequest):
    """
    Ask the KGP-Twin AI Assistant a question about the Digital Twin.

    The agent queries live sensor data via tools and generates a grounded answer.
    """
    if not HAS_OPENAI:
        raise HTTPException(
            status_code=500,
            detail="openai not installed. Run: pip install openai"
        )

    api_key = os.environ.get("OPENAI_API_KEY", "")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="OPENAI_API_KEY not set. Run: $env:OPENAI_API_KEY='sk-...'"
        )

    try:
        global _openai_client
        if _openai_client is None:
            _openai_client = OpenAI(api_key=api_key)
        client = _openai_client

        # Step 1: Initial LLM call with tools
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": req.question}
        ]

        tools_used = []

        # Multi-step tool calling (up to 3 rounds)
        for _ in range(3):
            response = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=messages,
                tools=TOOLS,
                temperature=0.3,
                max_tokens=500,
            )

            msg = response.choices[0].message

            # If no tool calls, we have the final answer
            if not msg.tool_calls:
                return AskResponse(
                    answer=msg.content or "No answer generated.",
                    tools_used=tools_used
                )

            # Execute tool calls
            messages.append(msg)

            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)
                tools_used.append(fn_name)

                tool_fn = TOOL_MAP.get(fn_name)
                if tool_fn:
                    if "query" in fn_args:
                        result = tool_fn(fn_args["query"])
                    else:
                        result = tool_fn()
                else:
                    result = f"Unknown tool: {fn_name}"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result
                })

        # Fallback: return whatever the last LLM response was
        return AskResponse(
            answer=msg.content if msg.content else "Could not generate answer.",
            tools_used=tools_used
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI error: {str(e)}")


@router.get("/health")
async def ai_health():
    """Check AI Assistant configuration status."""
    has_key = bool(os.environ.get("OPENAI_API_KEY", ""))
    return {
        "openai_installed": HAS_OPENAI,
        "openai_key_set": has_key,
        "model": OPENAI_MODEL,
        "status": "ready" if (HAS_OPENAI and has_key) else "not_configured",
        "missing": [] if has_key else ["OPENAI_API_KEY"],
    }
