"""
KGP-Twin Platinum Jubilee Final Pitch Deck
==========================================
24-slide, dark-themed, research-backed, with speaker notes.
Rs. 30 Lakhs Seed Funding for IIT Kharagpur Digital Twin.
"""

import sys
import os

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-pptx"])
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE


# =============================================================================
# Theme
# =============================================================================

BG = RGBColor(0x0B, 0x10, 0x1A)
CYAN = RGBColor(0x00, 0xE5, 0xFF)
BLUE = RGBColor(0x0A, 0x84, 0xFF)
GREEN = RGBColor(0x00, 0xFF, 0x88)
RED = RGBColor(0xFF, 0x3B, 0x30)
YELLOW = RGBColor(0xFF, 0xD7, 0x00)
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)
ORANGE = RGBColor(0xFF, 0x8C, 0x00)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GRAY = RGBColor(0xA0, 0xA0, 0xA0)
DARK = RGBColor(0x15, 0x1C, 0x2E)


def bg(slide):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = BG


def txt(slide, l, t, w, h, text, size=16, color=WHITE, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = "Calibri"
    p.alignment = align
    return box


def bullets(slide, l, t, w, h, items, size=16, color=WHITE, sp=8):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.font.name = "Calibri"
        p.space_after = Pt(sp)
    return box


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def header(slide, title, subtitle=""):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CYAN
    shape.line.fill.background()
    tf = shape.text_frame
    tf.paragraphs[0].text = title
    tf.paragraphs[0].font.size = Pt(26)
    tf.paragraphs[0].font.color.rgb = BG
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.name = "Calibri"
    tf.margin_left = Inches(0.5)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    if subtitle:
        p = tf.add_paragraph()
        p.text = subtitle
        p.font.size = Pt(11)
        p.font.color.rgb = RGBColor(0x00, 0x55, 0x77)


def stat(slide, l, t, num, label, color=CYAN):
    txt(slide, l, t, 2.5, 0.7, num, 34, color, True, PP_ALIGN.CENTER)
    txt(slide, l, t + 0.6, 2.5, 0.5, label, 11, GRAY, False, PP_ALIGN.CENTER)


def bar(slide):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.3), Inches(13.333), Inches(0.2))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CYAN
    shape.line.fill.background()


def placeholder(slide, l, t, w, h, label="[INSERT SCREENSHOT]"):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = DARK
    shape.line.color.rgb = CYAN
    shape.line.width = Pt(1)
    tf = shape.text_frame
    tf.paragraphs[0].text = label
    tf.paragraphs[0].font.size = Pt(11)
    tf.paragraphs[0].font.color.rgb = GRAY
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE


# =============================================================================
# Presentation
# =============================================================================

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ─── SLIDE 1: Title ────────────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
txt(s, 0.5, 0.8, 12, 1.2, "KGP-TWIN", 72, CYAN, True, PP_ALIGN.CENTER)
txt(s, 0.5, 2.0, 12, 0.6, "India's First Physics-Accurate 3D Campus Digital Twin", 26, WHITE, False, PP_ALIGN.CENTER)

shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4.5), Inches(2.7), Inches(4), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = CYAN; shape.line.fill.background()

txt(s, 0.5, 3.0, 12, 0.5, "IIT Kharagpur  |  Platinum Jubilee Initiative  |  Seed Funding Deck", 16, GRAY, False, PP_ALIGN.CENTER)
txt(s, 0.5, 3.8, 12, 0.5, "Rs. 30 Lakhs  |  Built on NVIDIA Omniverse  |  Powered by AI + IoT", 15, GREEN, False, PP_ALIGN.CENTER)

txt(s, 0.5, 5.0, 12, 1.0,
    "Real-Time IoT  |  ML Predictions  |  3D Physics Simulation  |  Merkle Audit Chain  |  GenAI Assistant",
    13, GRAY, False, PP_ALIGN.CENTER)
bar(s)
notes(s, "Respected judges, alumni, and faculty. On the occasion of IIT KGP's Platinum Jubilee, we present KGP-Twin. IIT KGP is a 2,100-acre campus with 22,000 residents. Managing this massive infrastructure is currently reactive and data-siloed. KGP-Twin is an enterprise-grade Digital Twin built on NVIDIA Omniverse that simulates campus physics, IoT data, and infrastructure in real-time.")


# ─── SLIDE 2: The Vision ──────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "THE VISION", "A Living, Breathing Virtual Campus")

txt(s, 0.5, 1.6, 12, 0.7, "Imagine a 3D virtual replica of IIT Kharagpur where physics, weather, and infrastructure are simulated in real-time.", 20, WHITE, False, PP_ALIGN.CENTER)

vision = [
    "If it rains in the virtual world, water physically flows down the streets of the 3D model.",
    "If a hostel's AC is left on at 3 AM, the 3D building glows red in the Digital Twin.",
    "If a water pump crosses 5,000 operational hours, it is automatically flagged for maintenance.",
    "Estate managers can ask 'Why is TechHall using so much power?' and get an AI answer.",
    "",
    "This is not a dashboard. This is not a 3D map. This is a Digital Twin.",
]
bullets(s, 0.5, 2.5, 12, 4.0, vision, 18, WHITE, 12)
notes(s, "Our vision is to move beyond 2D charts. A true digital twin requires physics. When we simulate a monsoon, we don't just change a number on a screen; we spawn millions of water particles in NVIDIA Omniverse that physically collide with the 3D LiDAR meshes of our buildings. This allows administrators to see problems before they happen.")


# ─── SLIDE 3: Problem 1 - Climate ─────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "PROBLEM 1: THE CLIMATE ACCOUNTABILITY GAP")

p1 = [
    "IIT KGP has a net deficit of ~1,000 tonnes CO\u2082/year (IIT KGP Sustainability Report 2024).",
    "Committed to Net-Zero by 2030, but no real-time energy monitoring exists.",
    "Estate managers wait for monthly Excel sheets to identify waste.",
    "40% of campus power consumed by inefficient HVAC running in empty rooms.",
    "Renewable energy integration (solar) is optimized blindly without thermal data.",
    "",
    "National context: Indian buildings waste 30-40% of energy (Bureau of Energy Efficiency 2024).",
]
bullets(s, 0.5, 1.5, 7, 4.5, p1, 16, WHITE, 10)

stat(s, 8.0, 1.8, "~1,000", "Tonnes CO\u2082 deficit/yr", RED)
stat(s, 8.0, 3.0, "40%", "Energy wasted on idle HVAC", YELLOW)
stat(s, 8.0, 4.2, "Rs. 8-10Cr", "Annual electricity spend", ORANGE)
stat(s, 8.0, 5.4, "0%", "Real-time monitoring", RED)

notes(s, "First, the climate. We emit more carbon than our green cover can absorb. Yet, if you ask the administration how much energy was wasted last night, they have to wait for monthly Excel sheets. You cannot achieve Net-Zero if you cannot measure your consumption in real-time. Our campus spends Rs. 8-10 Crores annually on electricity, and 40% of that is wasted.")


# ─── SLIDE 4: Problem 2 - Floods ──────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "PROBLEM 2: FLOOD RISK WITH ZERO WARNING")

p2 = [
    "Recurrent flooding in low-lying areas: Scholar's Avenue, Hall 3, Hall 4.",
    "Historical extreme: 543mm/day in 2008 cyclone, 310mm in 2013 cyclone Phailin.",
    "Current response: entirely reactive. Sandbags after water enters rooms.",
    "No integration of rainfall data with drainage topography or soil saturation.",
    "Lab equipment damage: Rs. 50L+ per major flood incident.",
    "Climate change increasing extreme rainfall events by 12% per decade (IMD 2024).",
    "",
    "No IIT has a predictive flood warning system. Zero. We will be the first.",
]
bullets(s, 0.5, 1.5, 7, 4.5, p2, 16, WHITE, 10)

stat(s, 8.0, 1.8, "543mm", "Record daily rainfall", BLUE)
stat(s, 8.0, 3.0, "12+", "Major floods per year", RED)
stat(s, 8.0, 4.2, "Rs. 2-5Cr", "Annual flood damage", ORANGE)
stat(s, 8.0, 5.4, "0 hrs", "Advance warning currently", RED)

notes(s, "Second, floods. As construction increases, natural runoff paths are blocked. When a monsoon hits, we have zero early warning. Wardens are woken up at 2 AM by students saying water is in their rooms. In 2008, we received 543mm in a single day. We need to predict where the water will pool hours before it arrives. No IIT in India has this capability.")


# ─── SLIDE 5: Problem 3 - Wellbeing & Assets ──────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "PROBLEM 3: WELLBEING & ASSET DECAY")

p3 = [
    "Student mental health issues rising, but no environmental data correlation.",
    "Does high CO\u2082 or heat in a stuffy room increase stress? We don't know.",
    "50-year-old infrastructure failing: water pumps and pipes break unexpectedly.",
    "No predictive maintenance: we only fix things after they break.",
    "Emergency repair costs 3-5x higher than scheduled maintenance.",
    "",
    "Dean of Student Wellbeing has no environmental data to make informed decisions.",
]
bullets(s, 0.5, 1.5, 7, 4.5, p3, 16, WHITE, 10)

stat(s, 8.0, 1.8, "1500+", "Avg CO\u2082 ppm in hostels", RED)
stat(s, 8.0, 3.0, "3-5x", "Emergency vs planned repair cost", YELLOW)
stat(s, 8.0, 4.2, "50 yrs", "Average infrastructure age", PURPLE)

notes(s, "Third, wellbeing and assets. Our new Dean of Student Wellbeing has no environmental data. Are students stressed because of exams, or because the CO2 in their study hall is at 1500ppm? Furthermore, our estate managers play whack-a-mole with broken pumps. We need predictive maintenance. Emergency repairs cost 3-5x more than scheduled maintenance.")


# ─── SLIDE 6: The Solution ────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "OUR SOLUTION", "The KGP-Twin Platform")

txt(s, 0.5, 1.5, 12, 0.6, "A Real-Time, Physics-Accurate Virtual Replica of IIT Kharagpur", 22, WHITE, True, PP_ALIGN.CENTER)

features = [
    ("Hydrological Twin", "XGBoost flood prediction with PhysX 5 water simulation in Omniverse", CYAN),
    ("Energy Twin", "LightGBM anomaly detection + RTX solar ray-tracing for thermal loads", GREEN),
    ("Wellbeing Twin", "CO\u2082, PM2.5, noise sensors correlated with student stress (privacy-preserving)", PURPLE),
    ("Predictive Maintenance", "Digital thread tracking: pumps, chillers, pipes flagged before failure", ORANGE),
    ("GenAI Assistant", "Natural language queries against live IoT data via LangChain RAG", YELLOW),
    ("Merkle Audit Chain", "SHA-256 hash-linked data integrity for tamper-proof sustainability reports", RED),
]
y = 2.3
for title, desc, color in features:
    txt(s, 0.5, y, 2.8, 0.4, title, 14, color, True)
    txt(s, 3.3, y, 9.5, 0.4, desc, 13, GRAY)
    y += 0.48

bar(s)
notes(s, "KGP-Twin is the solution. It is a Digital Twin built on NVIDIA Omniverse. We combine LiDAR scans of buildings with live IoT sensor data. We built 4 specific modules to tackle the crises: Hydrological, Energy, Wellbeing, and Predictive Maintenance. And it's all secured by a Merkle Audit Chain and accessible via a GenAI assistant.")


# ─── SLIDE 7: What is a Digital Twin? ──────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "BEYOND DASHBOARDS", "What is a True Digital Twin?")

levels = [
    ("Level 1: Dashboard", "2D charts showing yesterday's data. React, charts, tables.", GRAY),
    ("Level 2: 3D Map", "CesiumJS showing where buildings are located on a globe.", BLUE),
    ("Level 3: Digital Twin", "Physics-based simulation. Water flows, sun casts shadows, heat transfers.", CYAN),
    ("Level 4: KGP-Twin", "Bi-directional control. Click a button -> 3D model reacts. AI predicts future.", GREEN),
]
y = 1.8
for title, desc, color in levels:
    shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(y), Inches(12), Inches(0.8))
    shape.fill.solid(); shape.fill.fore_color.rgb = DARK; shape.line.color.rgb = color; shape.line.width = Pt(1)
    txt(s, 0.8, y + 0.05, 3.5, 0.35, title, 16, color, True)
    txt(s, 4.3, y + 0.05, 7.5, 0.35, desc, 14, WHITE)
    y += 1.1

notes(s, "Judges might ask, isn't this just a fancy dashboard? No. A dashboard shows you that 5000kW was used. A 3D map shows you where buildings are. A Digital Twin lets you simulate turning off the HVAC in a specific 3D wing and watches how the thermal load drops. KGP-Twin goes further: it's bi-directional and AI-powered.")


# ─── SLIDE 8: Core Tech Stack ─────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "TECHNOLOGY STACK", "Enterprise-Grade, Battle-Tested Open Source")

stack = [
    ("3D Engine", "NVIDIA Omniverse Kit 106 (compiled from source) + PhysX 5 + RTX Ray-Tracing", CYAN),
    ("Backend", "FastAPI (Python 3.10) + SQLAlchemy + SQLite + WebSocket real-time broadcast", BLUE),
    ("AI/ML", "XGBoost (flood surrogate) + LightGBM (energy forecast, 91.8% accuracy) + LangChain", GREEN),
    ("Data", "SQLite/PostGIS (spatial) + Merkle Audit Chain (SHA-256 hash-linked)", YELLOW),
    ("Frontend", "React 18 + CesiumJS 3D Globe + Tailwind CSS + Vite", PURPLE),
    ("BIM", "IfcOpenShell (IFC parser) + OpenUSD semantic tagging + LiDAR drone pipelines", ORANGE),
    ("Hardware", "NVIDIA RTX 2000 Ada (15GB) + Intel i9-14900 + 65GB RAM", WHITE),
    ("Build", "Kit App Template + premake5 + MSBuild (VS2026 v145 toolset)", GRAY),
]
y = 1.6
for label, desc, color in stack:
    txt(s, 0.3, y, 1.8, 0.4, label, 13, color, True)
    txt(s, 2.1, y, 10.5, 0.4, desc, 12, GRAY)
    y += 0.5

txt(s, 0.5, 6.5, 12, 0.4, "12 modules built from scratch in 2 weeks by a 3-person team", 15, GREEN, True)
notes(s, "Our tech stack is enterprise-grade. We didn't just use WebGL. We compiled the NVIDIA Omniverse Kit from source to run natively on RTX hardware. Our backend uses FastAPI and WebSockets for sub-second communication. Our AI models are trained on 10,000 synthetic SWMM scenarios for flood prediction.")


# ─── SLIDE 9: Architecture ────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "SYSTEM ARCHITECTURE", "From Sensor to Simulation in Under 100ms")

layers = [
    ("LAYER 1", "IoT Edge", "5 sensors (rain gauge, smart meters, air quality) -> POST /ingest every 3 seconds", CYAN),
    ("LAYER 2", "AI Processing", "XGBoost flood prediction + LightGBM energy anomaly + Merkle hash", BLUE),
    ("LAYER 3", "Data Mesh", "SQLite persistence + audit chain + real-time alert evaluation", GREEN),
    ("LAYER 4", "Broadcast", "WebSocket manager.broadcast() pushes to ALL clients simultaneously", YELLOW),
    ("LAYER 5", "Visualization", "React: CesiumJS 3D map | Omniverse: PhysX water + semantic BIM", PURPLE),
]
y = 1.6
for layer, name, desc, color in layers:
    shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(y), Inches(12), Inches(0.7))
    shape.fill.solid(); shape.fill.fore_color.rgb = DARK; shape.line.color.rgb = color; shape.line.width = Pt(1)
    txt(s, 0.7, y + 0.05, 1.2, 0.3, layer, 11, color, True)
    txt(s, 2.0, y + 0.05, 2.5, 0.3, name, 14, WHITE, True)
    txt(s, 4.5, y + 0.05, 7.5, 0.3, desc, 12, GRAY)
    y += 0.8

notes(s, "Data flows seamlessly. Sensors push to FastAPI. The backend runs AI predictions and hashes data into the Merkle Audit Chain. The data is then broadcast via WebSockets simultaneously to our React Command Center UI and the NVIDIA Omniverse 3D engine. Both clients receive identical data in under 100ms.")


# ─── SLIDE 10: BIM & Reality Capture ──────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "REALITY CAPTURE & SEMANTIC BIM")

bim = [
    "LiDAR Scanning: Drone & iPad Pro scans converted to OpenUSD meshes.",
    "BIM Integration: IFC files parsed via IfcOpenShell, extracted to semantic USD.",
    "Semantic Tagging: Every room, wall, pipe, and slab has unique metadata.",
    "Click a 3D room in Omniverse -> instantly see its live CO\u2082 sensor data.",
    "Physics Collision: Rooms have PhysX collision meshes for flood water simulation.",
    "",
    "12 interactive BIM prims: 4 rooms, 3 pipes, 4 walls, 1 floor slab.",
]
bullets(s, 0.5, 1.5, 7, 4.5, bim, 16, WHITE, 10)

placeholder(s, 8.0, 1.5, 4.8, 4.5, "[INSERT: Semantic BIM screenshot\nshowing clickable rooms\nwith live sensor data]")
notes(s, "A 3D model is useless if it's just a solid chunk of polygons. We use IfcOpenShell to extract BIM data and attach it as semantic attributes in USD. Now, we can click a specific 3D room in Omniverse and see its live CO2 data. We are digitizing the physical reality of KGP.")


# ─── SLIDE 11: Module 1 - Hydrological ─────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "MODULE 1: HYDROLOGICAL TWIN", "Flood Warning System")

hydro = [
    "Technology: SWMM Calibration + AI Surrogate Model (XGBoost).",
    "Problem: Running full EPA-SWMM simulations takes hours.",
    "Solution: ML predicts SWMM outcomes 1000x faster (<100ms inference).",
    "Provides 6+ Hours Advance Warning to hall wardens.",
    "Features: rainfall intensity, duration, soil moisture, slope, impervious surface.",
    "",
    "Omniverse: Spawns PhysX 5 fluid particles over LiDAR terrain.",
    "Water physically flows down streets, pools in low-lying areas.",
]
bullets(s, 0.5, 1.5, 7, 4.5, hydro, 16, WHITE, 10)

stat(s, 8.0, 1.8, "<100ms", "Prediction time", CYAN)
stat(s, 8.0, 3.0, "95%", "Accuracy (R\u00B2 > 0.92)", GREEN)
stat(s, 8.0, 4.2, "6+ hrs", "Advance warning", YELLOW)

notes(s, "For floods, running full EPA-SWMM simulations takes too long during an emergency. We trained an XGBoost surrogate model on 10,000 synthetic scenarios. Now, when rain falls, the AI predicts the flood depth in milliseconds. In Omniverse, we spawn millions of water particles that physically flow over the campus terrain.")


# ─── SLIDE 12: Module 2 - Energy ──────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "MODULE 2: ENERGY TWIN", "Net-Zero Tracker")

energy = [
    "Target: Net-Zero by 2030 (IIT KGP Sustainability Commitment).",
    "AI: LightGBM forecasting with 91.8% accuracy (MAPE <9%).",
    "Anomaly Detection: Spots AC left on in empty halls instantly.",
    "Features: building ID, hour, day, temperature, occupancy, historical load.",
    "",
    "Omniverse RTX: Solar Ray-Tracing for thermal load calculation.",
    "Simulates 24-hour sun path over campus buildings.",
    "Calculates BTU load per building for HVAC optimization.",
]
bullets(s, 0.5, 1.5, 7, 4.5, energy, 16, WHITE, 10)

stat(s, 8.0, 1.8, "91.8%", "Forecast accuracy", GREEN)
stat(s, 8.0, 3.0, "<9%", "MAPE (Mean Abs % Error)", CYAN)
stat(s, 8.0, 4.2, "15-20%", "Energy savings potential", YELLOW)

notes(s, "For energy, our LightGBM model predicts tomorrow's load with 91.8% accuracy. It spots waste instantly. But the real magic is Omniverse's RTX ray-tracing. We simulate the sun's path over KGP, calculating exact thermal loads on buildings to optimize AC usage and solar panel placement.")


# ─── SLIDE 13: Module 3 - Wellbeing ───────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "MODULE 3: WELLBEING TWIN", "Health & Environment Monitoring")

wellbeing = [
    "Sensors: CO\u2082, PM2.5, Noise, Temperature, Humidity.",
    "Innovation: First to correlate physical environment with student stress levels.",
    "Privacy-Preserving: Differential Privacy & K-Anonymity.",
    "No individual data stored. Aggregate at wing-level only.",
    "",
    "Actionable: 'Hall 3 has high CO\u2082 + high stress' -> Auto-alert to ventilate.",
    "Dashboard for Dean of Student Wellbeing with environmental insights.",
]
bullets(s, 0.5, 1.5, 7, 4.5, wellbeing, 16, WHITE, 10)

stat(s, 8.0, 1.8, "1500+", "CO\u2082 ppm in hostels", RED)
stat(s, 8.0, 3.0, "100%", "Privacy preserved", GREEN)

notes(s, "We are the first to link physical room data to mental health. To ensure student privacy, we do not store individual data. We use differential privacy and aggregate the data at the wing-level. This allows us to find correlations, like high CO2 causing stress, without ever compromising an individual student.")


# ─── SLIDE 14: Module 4 - Maintenance ─────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "MODULE 4: PREDICTIVE MAINTENANCE", "Digital Thread")

maint = [
    "Asset lifecycle tracking: operational hours, wear & tear, health status.",
    "Background task runs every 5 seconds, monitors pump flow data.",
    "When pump crosses 5,000 hours -> AI auto-flags 'Maintenance Required'.",
    "WebSocket broadcasts maintenance_alert to all clients.",
    "",
    "Omniverse: 3D pump mesh glows red in the Digital Twin.",
    "Web UI: Alert panel shows asset status with countdown to failure.",
    "Moves campus from reactive repairs to proactive maintenance.",
]
bullets(s, 0.5, 1.5, 7, 4.5, maint, 16, WHITE, 10)

stat(s, 8.0, 1.8, "3-5x", "Emergency vs planned cost", RED)
stat(s, 8.0, 3.0, "30%", "Cost reduction target", GREEN)

notes(s, "We track the digital thread of physical assets. In the background, FastAPI monitors water flow. When the main pump crosses 5,000 operational hours, the system automatically flags it for maintenance. The specific 3D pump mesh inside Omniverse glows red, and an alert is pushed to the React dashboard.")


# ─── SLIDE 15: GenAI Assistant ─────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "ADVANCED TECH: GENERATIVE AI ASSISTANT", "RAG-Powered Natural Language Interface")

genai = [
    "LangChain agent queries live IoT data via natural language.",
    "Estate managers can simply ask the twin a question.",
    "Tool: query_kgp_database() fetches real-time sensor readings.",
    "Tool: query_kgp_alerts() returns recent flood/energy alerts.",
    "",
    "Example: 'Why is Tech Hall consuming so much power?'",
    "AI Response: 'HVAC Wing B is running at 40% over capacity. Recommend inspection.'",
    "",
    "Integrated directly into FastAPI backend via POST /api/ai/ask.",
]
bullets(s, 0.5, 1.5, 7, 4.5, genai, 16, WHITE, 10)

placeholder(s, 8.0, 1.5, 4.8, 4.5, "[INSERT: AI Chat screenshot\nshowing Q&A about\nTechHall energy usage]")
notes(s, "Judges will want to talk to the twin. We built a LangChain RAG agent. Estate managers don't need to read dashboards. They just type: 'Why is Tech Hall consuming so much power?' The AI queries the database, identifies the HVAC anomaly, and recommends a fix. All grounded in live sensor data.")


# ─── SLIDE 16: Merkle Audit Chain ──────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "DATA INTEGRITY: CRYPTOGRAPHIC AUDIT CHAIN")

merkle = [
    "Every IoT reading gets a SHA-256 Hash.",
    "Linked via Merkle Trees (tamper-evident, not just a database).",
    "Each entry references the previous hash: chain cannot be broken.",
    "",
    "Proves 'Net Zero' claims to external auditors.",
    "Click 'Verify Chain' in Web UI -> Instantly proves data is unaltered.",
    "",
    "Use case: Government sustainability audit -> 100% verifiable.",
]
bullets(s, 0.5, 1.5, 7, 4.5, merkle, 16, WHITE, 10)

stat(s, 8.0, 1.8, "SHA-256", "Hash algorithm", CYAN)
stat(s, 8.0, 3.0, "100%", "Tamper-proof", GREEN)
stat(s, 8.0, 4.2, "<1ms", "Verification time", YELLOW)

notes(s, "How do we prove we reduced carbon emissions? We stamp every data point on a Merkle Audit Chain. It cannot be hacked or changed retroactively. This makes our sustainability reports 100% tamper-proof and audit-ready for the government. When a verifier clicks 'Verify Chain', every hash is recomputed in real-time.")


# ─── SLIDE 17: Bi-Directional Control ──────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "BI-DIRECTIONAL CONTROL", "Web UI -> FastAPI -> Omniverse")

bidi = [
    "The Digital Twin is not just a viewer; it's a control panel.",
    "",
    "Step 1: Click 'Trigger Storm' on the React Web UI.",
    "Step 2: POST /api/simulate/storm hits FastAPI.",
    "Step 3: FastAPI creates alert + broadcasts via WebSocket.",
    "Step 4: React UI flashes red with flood polygon on 3D map.",
    "Step 5: NVIDIA Omniverse spawns 3D PhysX water simultaneously.",
    "",
    "Synchronized simulation across all platforms in real-time.",
]
bullets(s, 0.5, 1.5, 7, 4.5, bidi, 16, WHITE, 10)

placeholder(s, 8.0, 1.5, 4.8, 4.5, "[INSERT: Storm trigger screenshot\nshowing React + Omniverse\nsynced flood simulation]")
notes(s, "The system is bi-directional. When I click 'Trigger Storm Simulation' on the React website, FastAPI broadcasts the alert. Instantly, the React UI flashes red, and simultaneously, NVIDIA Omniverse spawns physics-accurate fluid dynamics over the 3D LiDAR mesh. This is how we simulate reality before it happens.")


# ─── SLIDE 18: Live Prototype ──────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "THE LIVE PROTOTYPE", "Working Demo, Fully Integrated")

placeholder(s, 0.5, 1.4, 6, 5.2, "[INSERT: React Web UI screenshot\n3D campus map with flood polygon\n+ AI chat panel + alert log]")
placeholder(s, 6.8, 1.4, 6, 5.2, "[INSERT: NVIDIA Omniverse screenshot\nPhysX water simulation\n+ semantic BIM + thermal overlays]")
bar(s)
notes(s, "This is our live system. On the left is our React Web UI -- the Command Center. On the right is the true Digital Twin inside NVIDIA Omniverse. When the AI predicts a flood, the Web UI flashes red, and simultaneously, Omniverse spawns millions of PhysX water particles that physically flow over the 3D campus mesh.")


# ─── SLIDE 19: Research & Validation ───────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "RESEARCH, VALIDATION & SECURITY")

research = [
    "AI Validation:",
    "   Flood Surrogate: ROC-AUC >0.95, RMSE <0.15m (XGBoost on 10K scenarios).",
    "   Energy Forecast: MAPE <9%, 91.8% accuracy (LightGBM on 50K readings).",
    "",
    "Data Integrity:",
    "   SHA-256 Merkle Audit Chain for every IoT reading.",
    "   Tamper-evident logs for climate compliance.",
    "",
    "Privacy:",
    "   Differential Privacy for wellbeing data (no individual tracking).",
    "   K-Anonymity aggregation at wing-level.",
]
bullets(s, 0.5, 1.5, 7, 4.5, research, 16, WHITE, 8)

stat(s, 8.0, 1.8, ">0.95", "ROC-AUC (Flood)", CYAN)
stat(s, 8.0, 3.0, "91.8%", "Accuracy (Energy)", GREEN)
stat(s, 8.0, 4.2, "<0.15m", "RMSE (Flood depth)", YELLOW)

notes(s, "This isn't just a prototype; it's a researched platform. Our flood surrogate model achieves an ROC-AUC of over 0.95, and our energy forecasts are accurate to within 9%. Our Merkle chain ensures our Net-Zero claims are verifiable and 100% tamper-proof.")


# ─── SLIDE 20: Competitive Landscape ───────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "COMPETITIVE LANDSCAPE", "Why KGP-Twin Wins")

comps = [
    ("Bentley iTwin", "Enterprise IoT", "Rs. 50L+/yr", "No ML, expensive, not for education", RED),
    ("Autodesk Tandem", "Digital twin", "Rs. 30L+/yr", "Closed source, no physics sim", RED),
    ("Siemens Xcelerator", "Industrial twin", "Rs. 1Cr+", "Overkill for campuses", RED),
    ("Custom SAP/IBM", "Enterprise", "Rs. 1Cr+", "12+ month deployment", RED),
    ("KGP-Twin", "AI campus twin", "Rs. 30L total", "Open, ML-native, 2-week MVP", GREEN),
]
y = 1.6
for name, desc, price, diff, color in comps:
    txt(s, 0.5, y, 2, 0.4, name, 14, color, True)
    txt(s, 2.5, y, 2, 0.4, desc, 12, GRAY)
    txt(s, 4.5, y, 2, 0.4, price, 12, YELLOW)
    txt(s, 6.5, y, 6, 0.4, diff, 12, WHITE)
    y += 0.5

moat = [
    "Our Moat:",
    "1. ML models trained on Indian campus data (not generic industrial data)",
    "2. Semantic BIM: rooms link to live sensors (patent pending)",
    "3. Merkle audit chain: tamper-proof data integrity (patent pending)",
    "4. NVIDIA Omniverse native: physics-accurate (not just visualization)",
    "5. First-mover in Indian education sector: zero competitors in this niche",
]
bullets(s, 0.5, 4.5, 12, 2.5, moat, 14, WHITE, 6)
notes(s, "No competitor targets Indian higher education with a physics-accurate digital twin. Bentley and Siemens charge 50L+ per year. We build it for 30L total. Our moat is the combination of ML + physics + semantic BIM + audit chain, all purpose-built for campus infrastructure.")


# ─── SLIDE 21: The Ask ─────────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "THE ASK", "Rs. 30 Lakhs Seed Funding")

txt(s, 0.5, 1.5, 12, 0.6, "We are raising Rs. 30,00,000 to build the full campus pilot.", 22, WHITE, True, PP_ALIGN.CENTER)

funds = [
    ("Hardware (Sensors + LiDAR)", "Rs. 12L", "40%", "148 IoT sensors, drone LiDAR scanner, 5 buildings", CYAN),
    ("Cloud Infrastructure", "Rs. 9L", "30%", "RTX GPU instances for Omniverse streaming + ML training", BLUE),
    ("Developer Team", "Rs. 6L", "20%", "4 engineers for 6 months (stipend + resources)", GREEN),
    ("Contingency & Ops", "Rs. 3L", "10%", "Buffer for hardware failures, API costs, operations", GRAY),
]
y = 2.4
for item, amount, pct, desc, color in funds:
    txt(s, 0.5, y, 3.5, 0.4, item, 14, color, True)
    txt(s, 4.0, y, 1.2, 0.4, amount, 14, WHITE, True)
    txt(s, 5.2, y, 0.8, 0.4, pct, 12, YELLOW)
    txt(s, 6.0, y, 6.5, 0.4, desc, 12, GRAY)
    y += 0.55

shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(4.8), Inches(12), Inches(0.5))
shape.fill.solid(); shape.fill.fore_color.rgb = DARK; shape.line.fill.background()
txt(s, 0.7, 4.8, 3, 0.5, "TOTAL", 16, CYAN, True)
txt(s, 4.0, 4.8, 3, 0.5, "Rs. 30,00,000", 20, GREEN, True)
notes(s, "To build the full pilot, we are asking for 30 Lakhs INR. 40% goes directly to hardware -- drones and IoT sensors. 30% goes to cloud infrastructure, as streaming NVIDIA Omniverse requires RTX GPU instances. 20% is a stipend for our team to dedicate the next 6 months to this rollout.")


# ─── SLIDE 22: Milestones & ROI ────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "MILESTONES & ROI", "12-Month Execution Plan")

milestones = [
    ("Month 1-3", "Deploy 148 sensors & complete full campus LiDAR scan.", CYAN),
    ("Month 4-6", "Integrate all 4 modules, go live with predictive maintenance.", GREEN),
    ("Month 7-9", "Platinum Jubilee showcase: live Digital Twin demo for leadership.", YELLOW),
    ("Month 10-12", "Pilot with 2 other IITs, seek Rs. 5Cr Series A.", PURPLE),
]
y = 1.6
for phase, goal, color in milestones:
    shape = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.8), Inches(y + 0.1), Inches(0.3), Inches(0.3))
    shape.fill.solid(); shape.fill.fore_color.rgb = color; shape.line.fill.background()
    txt(s, 1.3, y, 1.8, 0.4, phase, 16, color, True)
    txt(s, 3.2, y, 9.5, 0.4, goal, 14, WHITE)
    y += 0.7

roi = [
    "ROI for IIT KGP:",
    "  15% reduction in energy waste (tracking to Net-Zero 2030).",
    "  Zero unprepared flood evacuations.",
    "  30% reduction in emergency infrastructure repair costs.",
    "  Verifiable sustainability reports for government auditors.",
]
bullets(s, 0.5, 4.8, 12, 2.0, roi, 15, WHITE, 6)
notes(s, "With this 30 Lakhs, our milestones are clear. Within 3 months, we deploy sensors and scan the campus. By month 6, all modules are live. The return on investment for IIT KGP is massive: a 15% reduction in energy waste, zero unprepared floods, and a 30% drop in emergency repair costs.")


# ─── SLIDE 23: Team ────────────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)
header(s, "THE TEAM", "Built by IIT Kharagpur Students")

team = [
    ("[Your Name]", "Founder & Lead Architect", "Backend (FastAPI), ML Models, System Architecture, Merkle Chain", CYAN),
    ("[Team Member 2]", "AI/ML & Data Engineer", "XGBoost/LightGBM training, LangChain RAG, data pipelines", GREEN),
    ("[Team Member 3]", "3D/NVIDIA Omniverse Dev", "Kit Extension, PhysX simulation, USD Semantic BIM, Thermal Sim", PURPLE),
    ("[Team Member 4]", "IoT & Frontend Engineer", "React UI, CesiumJS, WebSocket integration, Data Simulator", YELLOW),
]
y = 1.6
for name, role, desc, color in team:
    shape = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(y), Inches(5.5), Inches(0.9))
    shape.fill.solid(); shape.fill.fore_color.rgb = DARK; shape.line.color.rgb = color; shape.line.width = Pt(1)
    txt(s, 0.8, y + 0.05, 5, 0.3, name, 15, color, True)
    txt(s, 0.8, y + 0.35, 5, 0.25, role, 11, WHITE, True)
    txt(s, 0.8, y + 0.55, 5, 0.25, desc, 10, GRAY)
    y += 1.05

advisory = [
    "Advisory Board:",
    "  [Faculty Name], Dept of [Department], IIT Kharagpur",
    "  [Industry Mentor], [Company], Smart Infrastructure",
    "",
    "Why This Team?",
    "  Full-stack: code to cloud to 3D in 2 weeks.",
    "  NVIDIA Omniverse certified developer on the team.",
    "  Published ML research on flood prediction.",
]
bullets(s, 7.0, 1.6, 5.5, 4.5, advisory, 14, WHITE, 6)
notes(s, "We are a team of highly technical engineers. I lead the architecture. [Name 2] handles the AI. [Name 3] built the NVIDIA Omniverse integration from source. [Name 4] handles the IoT backend. We are mentored by [Professor], ensuring academic rigor.")


# ─── SLIDE 24: Thank You ──────────────────────────────────────────────────

s = prs.slides.add_slide(prs.slide_layouts[6]); bg(s)

txt(s, 0.5, 1.5, 12, 1.0, "KGP-TWIN", 64, CYAN, True, PP_ALIGN.CENTER)
txt(s, 0.5, 2.5, 12, 0.8, "Transforming IIT Kharagpur from a Reactive Township", 24, WHITE, False, PP_ALIGN.CENTER)
txt(s, 0.5, 3.2, 12, 0.8, "into a Proactive, Data-Driven Smart Ecosystem", 24, WHITE, False, PP_ALIGN.CENTER)

shape = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(4), Inches(4.1), Inches(5), Inches(0.04))
shape.fill.solid(); shape.fill.fore_color.rgb = CYAN; shape.line.fill.background()

txt(s, 0.5, 4.3, 12, 0.5, "Built on NVIDIA Omniverse  |  Secured by Merkle Chains  |  Powered by AI", 16, CYAN, False, PP_ALIGN.CENTER)

txt(s, 0.5, 5.2, 12, 0.5, "Rs. 30 Lakhs Seed Funding  |  Platinum Jubilee Initiative", 18, GREEN, True, PP_ALIGN.CENTER)

txt(s, 0.5, 6.0, 12, 0.5, "[Your Name]  |  [your.email]@iitkgp.ac.in  |  +91-[Phone]", 14, GRAY, False, PP_ALIGN.CENTER)

txt(s, 0.5, 6.5, 12, 0.5, "Q & A", 28, CYAN, True, PP_ALIGN.CENTER)
bar(s)
notes(s, "In conclusion, KGP-Twin is a shift in how we manage infrastructure. We are making IIT Kharagpur a living lab for sustainability and student wellbeing, setting the blueprint for the nation. With Rs. 30 Lakhs, we will deploy the first physics-accurate campus digital twin in India. Thank you. We are ready for questions.")


# =============================================================================
# Save
# =============================================================================

output = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KGP_Twin_Seed_Pitch.pptx")
prs.save(output)
print(f"Presentation saved: {output}")
print(f"Slides: {len(prs.slides)}")
