import streamlit as st
import pandas as pd
import json
import math
import time
import os
import io
import plotly.express as px
import folium
from streamlit_folium import st_folium

# ---------------------------------------------------------
# Page Configurations & Setup
# ---------------------------------------------------------
st.set_page_config(
    page_title="EcoMatch AI - Industrial Symbiosis Matchmaker",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# Dynamic CSS Injection (Aesthetics & Custom Themes)
# ---------------------------------------------------------
st.markdown("""
<style>
    /* Import Inter font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main container background */
    .stApp {
        background-color: #F8FAF9;
    }
    
    /* Sleek Title Header */
    .header-container {
        padding: 2rem 0rem 1rem 0rem;
        border-bottom: 2px solid #E8F0EB;
        margin-bottom: 2rem;
    }
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #134e3a; /* Deep Emerald */
        margin: 0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #4A5D4E; /* Charcoal Green */
        margin-top: 0.5rem;
        font-weight: 400;
    }
    
    /* Styled Metric Cards */
    .metric-card {
        background-color: #ffffff;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.03);
        border: 1px solid #E2E8F0;
        border-left: 5px solid #2D6A4F; /* Forest Green */
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(45, 106, 79, 0.08);
    }
    .metric-label {
        font-size: 0.9rem;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #134e3a;
        margin-top: 0.5rem;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #8EA885; /* Soft Sage */
        font-weight: 500;
        margin-top: 0.2rem;
    }
    
    /* Match Card UI styling */
    .match-container {
        background-color: #ffffff;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.02);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        position: relative;
        overflow: hidden;
        transition: transform 0.2s;
    }
    .match-container:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.05);
    }
    .match-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 0.75rem;
        margin-bottom: 1rem;
    }
    .match-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1E293B;
    }
    .confidence-badge {
        font-size: 0.85rem;
        font-weight: 700;
        padding: 0.25rem 0.75rem;
        border-radius: 9999px;
        background-color: #E8F0EB;
        color: #2D6A4F;
        border: 1px solid #A9C3B4;
    }
    
    /* Ingestion Forms Styling */
    .ingest-box-a {
        background-color: #E8F0EB;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #A9C3B4;
        margin-bottom: 1.5rem;
    }
    .ingest-box-b {
        background-color: #E2E8F0;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #CBD5E1;
        margin-bottom: 1.5rem;
    }
    
    /* Button Customization */
    div.stButton > button {
        background-color: #2D6A4F; /* Forest green */
        color: white !important;
        font-weight: 600;
        border-radius: 8px;
        border: none;
        padding: 0.6rem 1.5rem;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        background-color: #1B4332; /* Darker green */
        box-shadow: 0 4px 15px rgba(45, 106, 79, 0.3);
        transform: translateY(-1px);
    }
    
    /* Custom Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 48px;
        white-space: pre-wrap;
        background-color: #E8F0EB;
        border-radius: 8px 8px 0px 0px;
        padding-top: 8px;
        padding-bottom: 8px;
        padding-left: 20px;
        padding-right: 20px;
        border: 1px solid #E2E8F0;
        border-bottom: none;
        font-weight: 600;
        color: #4A5D4E;
    }
    .stTabs [aria-selected="true"] {
        background-color: #2D6A4F !important;
        color: white !important;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Safe API Key retrieval fallback loop (Gemini only)
# ---------------------------------------------------------
active_api_key = None

try:
    if "GEMINI_API_KEY" in st.secrets:
        active_api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

# Sidebar Key Input & Status
if not active_api_key:
    st.sidebar.markdown("### 🔑 API Configuration")
    active_api_key = st.sidebar.text_input(
        "Enter Google Gemini API Key:",
        type="password",
        help="Get a key from Google AI Studio. Required for semantic matching reasoning."
    )
    if not active_api_key:
        st.markdown("""
        <div style="background-color: #FEE2E2; padding: 2rem; border-radius: 12px; border: 1px solid #FCA5A5; margin-bottom: 2rem;">
            <h3 style="color: #991B1B; margin: 0 0 0.5rem 0;">⚠️ Security Notice: Gemini API Key Required</h3>
            <p style="color: #7F1D1D; margin: 0;">Please provide your Google Gemini API Key in the sidebar settings. Without a key, the Multi-Agent matching routines are suspended to prevent application exceptions.</p>
        </div>
        """, unsafe_allow_html=True)
        st.stop()
else:
    st.sidebar.success("🟢 API Key Loaded in Background")

# ---------------------------------------------------------
# Helper Functions (Distance & Coordinate Resolution)
# ---------------------------------------------------------
def get_lat_lon(location):
    """Retrieve latitude & longitude for standard mock locations."""
    loc_map = {
        "charlotte": (35.2271, -80.8431),
        "seattle": (47.6062, -122.3321),
        "austin": (30.2672, -97.7431),
        "baton rouge": (30.4515, -91.1871),
        "san jose": (37.3382, -121.8863),
        "richmond": (37.5407, -77.4360),
        "portland": (45.5152, -122.6784),
        "san antonio": (29.4241, -98.4936),
        "houston": (29.7604, -95.3698),
        "oakland": (37.8044, -122.2712),
        "round rock": (30.5083, -97.6789),
        "san marcos": (29.8833, -97.9414),
        "buda": (30.0841, -97.8436),
        "bastrop": (30.1105, -97.3153)
    }
    cleaned = location.split(",")[0].strip().lower()
    if cleaned not in loc_map:
        # Stable mock coordinate generation based on city name hash
        h = hash(cleaned)
        lat = 30.0 + (abs(h) % 15)
        lon = -120.0 + (abs(h * 31) % 45)
        return lat, lon
    return loc_map[cleaned]

def haversine_math(lat1, lon1, lat2, lon2):
    """Calculate the great-circle distance between two coordinates in miles."""
    R = 3958.8  # Earth radius in miles
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ---------------------------------------------------------
# Mock Data Initialization
# ---------------------------------------------------------
def init_session_state():
    if "supplies" not in st.session_state:
        st.session_state.supplies = [
            {
                "id": "S1",
                "company": "Apex Textiles",
                "industry": "Textiles",
                "material": "Mixed cotton scrap fabric",
                "quantity": 0.5,  # 500kg converted to 0.5 tons
                "city": "Charlotte, NC",
                "latitude": 35.2271,
                "longitude": -80.8431,
                "details": "Unused cotton fabric scraps from garment sewing."
            },
            {
                "id": "S2",
                "company": "Brewery District Co.",
                "industry": "Food Processing",
                "material": "Spent coffee grounds",
                "quantity": 12.0,
                "city": "Seattle, WA",
                "latitude": 47.6062,
                "longitude": -122.3321,
                "details": "Spent coffee grounds from commercial brewing operations."
            },
            {
                "id": "S3",
                "company": "BuildCo Demolition",
                "industry": "Construction",
                "material": "Crushed concrete aggregates",
                "quantity": 45.0,
                "city": "Austin, TX",
                "latitude": 30.2672,
                "longitude": -97.7431,
                "details": "Aggregates recovered from concrete foundation demolition."
            },
            {
                "id": "S4",
                "company": "ChemTech Solutions",
                "industry": "Chemicals",
                "material": "By-product industrial gypsum",
                "quantity": 15.0,
                "city": "Baton Rouge, LA",
                "latitude": 30.4515,
                "longitude": -91.1871,
                "details": "Desulfurization flue gas gypsum by-product."
            },
            {
                "id": "S5",
                "company": "CircuitRecycle LLC",
                "industry": "Electronics",
                "material": "Non-functional fiberglass PCB substrates",
                "quantity": 2.5,
                "city": "San Jose, CA",
                "latitude": 37.3382,
                "longitude": -121.8863,
                "details": "Stripped fiberglass epoxy substrates."
            }
        ]
        
    if "demands" not in st.session_state:
        st.session_state.demands = [
            {
                "id": "D1",
                "company": "EcoInsulate Ltd.",
                "industry": "Construction",
                "material": "Raw cellulosic fibers",
                "quantity": 0.8,  # 800kg converted to 0.8 tons
                "city": "Richmond, VA",
                "latitude": 37.5407,
                "longitude": -77.4360,
                "details": "Raw fibers requested for insulation production lines."
            },
            {
                "id": "D2",
                "company": "GreenGrow Fertilizer",
                "industry": "Food Processing",
                "material": "Nitrogen-rich organic waste",
                "quantity": 10.0,
                "city": "Portland, OR",
                "latitude": 45.5152,
                "longitude": -122.6784,
                "details": "Nitrogen-rich composting base stock feedstock."
            },
            {
                "id": "D3",
                "company": "RoadBase Infrastructure",
                "industry": "Construction",
                "material": "Sub-base fill aggregate",
                "quantity": 100.0,
                "city": "San Antonio, TX",
                "latitude": 29.4241,
                "longitude": -98.4936,
                "details": "Inert fill aggregates for highway foundations."
            },
            {
                "id": "D4",
                "company": "PlasterBoard Systems",
                "industry": "Construction",
                "material": "Gypsum feedstock",
                "quantity": 30.0,
                "city": "Houston, TX",
                "latitude": 29.7604,
                "longitude": -95.3698,
                "details": "Feedstock gypsum calcium sulfate."
            },
            {
                "id": "D5",
                "company": "PolymerComposite Group",
                "industry": "Chemicals",
                "material": "Fiberglass reinforcing agents",
                "quantity": 5.0,
                "city": "Oakland, CA",
                "latitude": 37.8044,
                "longitude": -122.2712,
                "details": "Shredded composite reinforcing fillers."
            }
        ]
        
    if "transactions" not in st.session_state:
        st.session_state.transactions = [
            {
                "id": "TX101",
                "supply_company": "Brewery District Co.",
                "demand_company": "GreenGrow Fertilizer",
                "material": "Spent coffee grounds",
                "quantity": 10.0,
                "unit": "tons",
                "carbon_saved_kg": 24200,
                "value_exchanged": 3600.0,
                "date": "2026-06-15",
                "status": "Completed"
            },
            {
                "id": "TX102",
                "supply_company": "Apex Textiles",
                "demand_company": "EcoInsulate Ltd.",
                "material": "Mixed cotton scrap fabric",
                "quantity": 0.5,
                "unit": "tons",
                "carbon_saved_kg": 2850,
                "value_exchanged": 850.0,
                "date": "2026-06-16",
                "status": "In Transit"
            },
            {
                "id": "TX103",
                "supply_company": "BuildCo Demolition",
                "demand_company": "RoadBase Infrastructure",
                "material": "Crushed concrete aggregates",
                "quantity": 45.0,
                "unit": "tons",
                "carbon_saved_kg": 3950,
                "value_exchanged": 5400.0,
                "date": "2026-06-17",
                "status": "Contract Signed"
            }
        ]

    if "matches" not in st.session_state:
        st.session_state.matches = []
        st.session_state.last_calculated = None

init_session_state()

# ---------------------------------------------------------
# Agentic Matching Engine Logic
# ---------------------------------------------------------
def fallback_matchmaker_engine(supplies, demands):
    """Agent 1 & 2 Rule-based fallback classifier."""
    matches = []
    initial_match_ids = {
        ("S1", "D1"), ("S2", "D2"), ("S3", "D3"), ("S4", "D4"), ("S5", "D5")
    }
    
    for s in supplies:
        for d in demands:
            s_id, d_id = s["id"], d["id"]
            s_mat, d_mat = s["material"].lower(), d["material"].lower()
            
            match_found = False
            confidence = 50
            explanation = ""
            
            if (s_id, d_id) in initial_match_ids:
                match_found = True
                if s_id == "S1" and d_id == "D1":
                    confidence = 92
                    explanation = "Apex Textiles' cotton scrap fabrics are 100% organic cellulose fibers. EcoInsulate processes raw cellulose into attic insulation. Replaces virgin wood pulp or fiberglass."
                elif s_id == "S2" and d_id == "D2":
                    confidence = 95
                    explanation = "Spent coffee grounds are highly nitrogenous organic matter. GreenGrow Fertilizer can blend them directly into composting feedstock to replace synthetic nitrogen."
                elif s_id == "S3" and d_id == "D3":
                    confidence = 88
                    explanation = "BuildCo's crushed concrete aggregate meets highway subgrade foundation standards, bypassing virgin rock extraction."
                elif s_id == "S4" and d_id == "D4":
                    confidence = 90
                    explanation = "Desulfurized gypsum by-product chemically matches plasterboard manufacturing requirements."
                elif s_id == "S5" and d_id == "D5":
                    confidence = 85
                    explanation = "Shredded composite board scrap serves as low-cost structural reinforcing fillers for resins."
            else:
                # Basic keyword heuristics
                cotton_keywords = ["cotton", "textile", "fabric", "garment", "fiber", "scraps"]
                cellulose_keywords = ["insulation", "cellulosic", "cellulose", "fiber", "stuffing", "wool"]
                coffee_keywords = ["coffee", "organic", "food", "waste", "spent grounds"]
                fertilizer_keywords = ["fertilizer", "compost", "nitrogen", "soil", "composting"]
                concrete_keywords = ["concrete", "demolition", "cement", "aggregate", "rubble"]
                road_keywords = ["road", "sub-base", "base", "highway", "infrastructure", "fill"]
                gypsum_keywords = ["gypsum", "flue gas", "calcium sulfate"]
                plaster_keywords = ["plaster", "wallboard", "sheetrock", "board", "feedstock"]
                fiberglass_keywords = ["fiberglass", "pcb", "substrate", "circuit"]
                composite_keywords = ["composite", "polymer", "resin", "reinforce", "reinforcing", "filler"]
                
                if any(k in s_mat for k in cotton_keywords) and any(k in d_mat for k in cellulose_keywords):
                    match_found = True
                    confidence = 86
                    explanation = f"Textile Circularity Match: {s['company']}'s raw scraps serve as a cellulosic fiber alternative for {d['company']}."
                elif any(k in s_mat for k in coffee_keywords) and any(k in d_mat for k in fertilizer_keywords):
                    match_found = True
                    confidence = 90
                    explanation = f"Organic Agriculture Match: Nitrogenous compost value of {s['material']} replaces chemical fertilizers for {d['company']}."
                elif any(k in s_mat for k in concrete_keywords) and any(k in d_mat for k in road_keywords):
                    match_found = True
                    confidence = 83
                    explanation = f"Recycled Mineral Aggregates Match: Crushed structural elements replace quarried subgrade fills for highway foundation."
                elif any(k in s_mat for k in gypsum_keywords) and any(k in d_mat for k in plaster_keywords):
                    match_found = True
                    confidence = 88
                    explanation = f"Industrial By-product Swap: Synthetic flue gas gypsum is chemically equivalent to plasterboard feedstocks."
                elif any(k in s_mat for k in fiberglass_keywords) and any(k in d_mat for k in composite_keywords):
                    match_found = True
                    confidence = 80
                    explanation = f"Reinforcement Filler Symbiosis: Ground composite fibers replace virgin polymer matrix reinforcing agents."
                elif s["industry"] == d["industry"]:
                    match_found = True
                    confidence = 70
                    explanation = f"Sector Overlap: Both operate in '{s['industry']}'. Material properties suggest compatibility."
                elif len(set(s_mat.split()) & set(d_mat.split())) > 0:
                    match_found = True
                    confidence = 65
                    explanation = f"Shared Keywords: Matched based on textual description similarities: '{s['material']}' and '{d['material']}'."

            if match_found:
                dist = haversine_math(s["latitude"], s["longitude"], d["latitude"], d["longitude"])
                matched_qty_tons = min(s["quantity"], d["quantity"])
                matched_qty_kg = matched_qty_tons * 1000.0
                
                c_factor = 1.5
                if "cotton" in s_mat or "textile" in s_mat or "fabric" in s_mat:
                    c_factor = 5.5
                elif "coffee" in s_mat or "organic" in s_mat or "food" in s_mat:
                    c_factor = 2.2
                elif "concrete" in s_mat or "aggregate" in s_mat:
                    c_factor = 0.08
                elif "gypsum" in s_mat:
                    c_factor = 0.18
                elif "fiberglass" in s_mat or "pcb" in s_mat:
                    c_factor = 1.8
                
                avoided_production_emissions = matched_qty_kg * c_factor
                recycled_footprint = avoided_production_emissions * 0.10
                shipping_saved = matched_qty_kg * 0.00015 * (1000 - dist)
                carbon_saved_kg = avoided_production_emissions - recycled_footprint + shipping_saved
                
                comp_text = f"Sourcing secondary {s['material']} from {s['company']} ({s['city']}) saves {carbon_saved_kg:,.0f} kg CO2e and diverts {matched_qty_tons:,.2f} tons from landfills."
                
                matches.append({
                    "supply_id": s_id,
                    "demand_id": d_id,
                    "confidence": confidence,
                    "explanation": explanation,
                    "local_distance_miles": round(dist),
                    "landfill_diverted_tons": round(matched_qty_tons, 2),
                    "carbon_saved_kg": round(carbon_saved_kg),
                    "comparison_text": comp_text
                })
                
    return sorted(matches, key=lambda x: x["confidence"], reverse=True)


def run_gemini_matchmaker(supplies, demands, api_key):
    """Agent 1 Matchmaker using Google Gemini API."""
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)
        
        supplies_data = [{
            "id": s["id"], "company": s["company"], "industry": s["industry"], 
            "material": s["material"], "quantity": s["quantity"], "unit": "tons", 
            "location": s["city"], "details": s.get("details", "")
        } for s in supplies]
        
        demands_data = [{
            "id": d["id"], "company": d["company"], "industry": d["industry"], 
            "material": d["material"], "quantity": d["quantity"], "unit": "tons", 
            "location": d["city"], "details": d.get("details", "")
        } for d in demands]
        
        prompt = f"""
You are the Lead Matchmaker Agent at EcoMatch AI. Your role is to identify Industrial Symbiosis matches between "Waste Supplies" (materials companies want to get rid of) and "Raw Material Demands" (materials companies need as inputs).

Here are the active Waste Supplies:
{json.dumps(supplies_data, indent=2)}

Here are the active Raw Material Demands:
{json.dumps(demands_data, indent=2)}

Identify valid compatibilities (e.g. matching cotton textile scraps with cellulose fibers). Calculate a "Confidence Score" (0-100).
Return a JSON array of matches. Do not include any markdown styling, just the raw JSON. The JSON structure:
[
  {{
    "supply_id": "S1",
    "demand_id": "D1",
    "confidence": 85,
    "explanation": "Apex Textiles' cotton scraps can be mechanically shredded into raw cellulosic fibers, satisfying EcoInsulate's demand."
  }}
]
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        
        text = response.text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            if lines[0].startswith("```json"):
                text = "\n".join(lines[1:-1])
            elif lines[0].startswith("```"):
                text = "\n".join(lines[1:-1])
        return json.loads(text)
    except Exception as e:
        st.warning(f"Gemini API matching error: {e}. Falling back to Rule-based engine.")
        return None


def run_gemini_impact_calculator(matches, supplies, demands, api_key):
    """Agent 2 LCA Impact Calculator using Google Gemini API."""
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)
        
        supplies_dict = {s["id"]: s for s in supplies}
        demands_dict = {d["id"]: d for d in demands}
        
        matches_data = []
        for m in matches:
            s_id, d_id = m["supply_id"], m["demand_id"]
            if s_id in supplies_dict and d_id in demands_dict:
                s, d = supplies_dict[s_id], demands_dict[d_id]
                matches_data.append({
                    "supply_id": s_id, "demand_id": d_id,
                    "supply_material": s["material"], "supply_quantity": s["quantity"],
                    "supply_unit": "tons", "supply_location": s["city"],
                    "demand_material": d["material"], "demand_quantity": d["quantity"],
                    "demand_unit": "tons", "demand_location": d["city"]
                })
                
        if not matches_data:
            return []
            
        prompt = f"""
You are the Environmental Impact Calculator Agent at EcoMatch AI. For these matches:
{json.dumps(matches_data, indent=2)}

Estimate carbon emissions saved by sourcing waste materials locally:
1. Virgin Production Carbon Footprint:
   - Textiles: 6.0 kg CO2e/kg
   - Coffee/Organic waste: 2.5 kg CO2e/kg
   - Concrete/Aggregate: 0.08 kg CO2e/kg
   - Gypsum: 0.2 kg CO2e/kg
   - Fiberglass/Composites: 2.0 kg CO2e/kg
   - Other: 1.5 kg CO2e/kg
2. Waste processing footprint = 10% of virgin.
3. Shipping:
   - Road transport: 0.15 kg CO2e per ton-mile (0.00015 kg CO2e per kg-mile)
   - Baseline virgin transport = 1000 miles.
   - Local transport = Distance between cities (e.g. Seattle to Portland ~150 miles, Austin to San Antonio ~80 miles). Sourcing locally saves shipping emissions.

Return a JSON array of scorecards:
[
  {{
    "supply_id": "S1",
    "demand_id": "D1",
    "local_distance_miles": 250,
    "landfill_diverted_tons": 0.5,
    "carbon_saved_kg": 2850,
    "comparison_text": "Sourcing textile scrap from Charlotte instead of virgin fibers saves 2,850 kg CO2e and diverts 0.5 tons of waste from landfills."
  }}
]
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(response_mime_type="application/json")
        )
        
        text = response.text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            if lines[0].startswith("```json"):
                text = "\n".join(lines[1:-1])
            elif lines[0].startswith("```"):
                text = "\n".join(lines[1:-1])
        return json.loads(text)
    except Exception as e:
        st.warning(f"Gemini Impact calculations failed: {e}. Falling back to calculations.")
        return None


def trigger_matching_run(api_key=None):
    """Triggers Multi-Agent calculations or fallbacks."""
    with st.spinner("🤖 Multi-Agent Engine Processing Matches..."):
        fallback_matches = fallback_matchmaker_engine(st.session_state.supplies, st.session_state.demands)
        
        if api_key:
            gemini_matches = run_gemini_matchmaker(st.session_state.supplies, st.session_state.demands, api_key)
            if gemini_matches:
                scorecards = run_gemini_impact_calculator(gemini_matches, st.session_state.supplies, st.session_state.demands, api_key)
                if scorecards:
                    scorecard_map = {(sc["supply_id"], sc["demand_id"]): sc for sc in scorecards}
                    assembled = []
                    for m in gemini_matches:
                        key = (m["supply_id"], m["demand_id"])
                        if key in scorecard_map:
                            sc = scorecard_map[key]
                            assembled.append({
                                "supply_id": m["supply_id"],
                                "demand_id": m["demand_id"],
                                "confidence": m["confidence"],
                                "explanation": m["explanation"],
                                "local_distance_miles": sc["local_distance_miles"],
                                "landfill_diverted_tons": sc["landfill_diverted_tons"],
                                "carbon_saved_kg": sc["carbon_saved_kg"],
                                "comparison_text": sc["comparison_text"]
                            })
                        else:
                            fallback_d = [x for x in fallback_matches if x["supply_id"] == m["supply_id"] and x["demand_id"] == m["demand_id"]]
                            if fallback_d:
                                assembled.append({**m, **fallback_d[0]})
                            else:
                                assembled.append(m)
                    st.session_state.matches = assembled
                    st.session_state.last_calculated = time.strftime("%H:%M:%S")
                    return
        
        st.session_state.matches = fallback_matches
        st.session_state.last_calculated = time.strftime("%H:%M:%S")

# First run checks
if not st.session_state.matches:
    trigger_matching_run(active_api_key)

# ---------------------------------------------------------
# UI Header Section
# ---------------------------------------------------------
st.markdown("""
<div class="header-container">
    <h1 class="main-title">🍃 EcoMatch AI</h1>
    <div class="subtitle">Autonomous Circular Symbiosis & Waste-to-Market Intelligent Ledger</div>
</div>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# Sidebar System Actions
# ---------------------------------------------------------
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Ledger state")
st.sidebar.markdown(f"**Supply Entries:** {len(st.session_state.supplies)}")
st.sidebar.markdown(f"**Demand Entries:** {len(st.session_state.demands)}")
st.sidebar.markdown(f"**AI Identified Matches:** {len(st.session_state.matches)}")

if st.sidebar.button("🔄 Recalculate Matches"):
    trigger_matching_run(active_api_key)
    st.toast("Recalculated compatibility vectors!", icon="🤖")

if st.sidebar.button("🗑️ Reset Database"):
    st.session_state.clear()
    init_session_state()
    trigger_matching_run(active_api_key)
    st.rerun()

# ---------------------------------------------------------
# Main Tabs Configuration
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📊 At a Glance (Dashboard)", "📥 Ingest Materials", "♻️ AI Matchmaking Engine"])

# ---------------------------------------------------------
# Tab 1: Dashboard Analytics Tab ("At a Glance")
# ---------------------------------------------------------
with tab1:
    completed_tx = [tx for tx in st.session_state.transactions if tx["status"] in ["Completed", "In Transit", "Contract Signed"]]
    
    total_diverted = sum(tx["quantity"] for tx in completed_tx)
    total_carbon = sum(tx["carbon_saved_kg"] for tx in completed_tx)
    total_value = sum(tx["value_exchanged"] for tx in completed_tx)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Waste Diverted</div>
            <div class="metric-value">{total_diverted:,.1f} Tons</div>
            <div class="metric-sub">♻️ Landfill diversion rate: 100%</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #8EA885;">
            <div class="metric-label">Emissions Saved</div>
            <div class="metric-value">{total_carbon:,.0f} kg CO2e</div>
            <div class="metric-sub">🌿 Equivalent to {int(total_carbon/22):,} trees planted / yr</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"""
        <div class="metric-card" style="border-left-color: #134e3a;">
            <div class="metric-label">Economic Value Exchanged</div>
            <div class="metric-value">${total_value:,.2f}</div>
            <div class="metric-sub">💰 Circulated in local symbiosis cycles</div>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # OPEN-SOURCE INTERACTIVE MAPPING (OpenStreetMap)
    st.subheader("🗺️ National Circular Symbiosis Network")
    st.markdown("Pins represent Waste Supplies (Green) and Material Demands (Blue). Connecting lines indicate active circular matches.")
    
    # Initialize Folium Map centered in US with OpenStreetMap
    m = folium.Map(
        location=[38.0, -96.0], 
        zoom_start=4, 
        tiles="OpenStreetMap"
    )
    
    # Render Supplies (Green Pins)
    for s in st.session_state.supplies:
        if s.get("latitude") and s.get("longitude"):
            folium.Marker(
                location=[s["latitude"], s["longitude"]],
                popup=folium.Popup(
                    f"<b>📤 {s['company']} (Supply)</b><br>"
                    f"Material: {s['material']}<br>"
                    f"Qty: {s['quantity']:.1f} Tons<br>"
                    f"City: {s['city']}", 
                    max_width=300
                ),
                icon=folium.Icon(color="green", icon="leaf")
            ).add_to(m)
            
    # Render Demands (Blue Pins)
    for d in st.session_state.demands:
        if d.get("latitude") and d.get("longitude"):
            folium.Marker(
                location=[d["latitude"], d["longitude"]],
                popup=folium.Popup(
                    f"<b>🏭 {d['company']} (Demand)</b><br>"
                    f"Material: {d['material']}<br>"
                    f"Qty: {d['quantity']:.1f} Tons<br>"
                    f"City: {d['city']}", 
                    max_width=300
                ),
                icon=folium.Icon(color="blue", icon="industry", prefix="fa")
            ).add_to(m)
            
    # Render connecting lines for successfully matched pairs
    supplies_dict = {s["id"]: s for s in st.session_state.supplies}
    demands_dict = {d["id"]: d for d in st.session_state.demands}
    
    for match in st.session_state.matches:
        s_id = match["supply_id"]
        d_id = match["demand_id"]
        if s_id in supplies_dict and d_id in demands_dict:
            s, d = supplies_dict[s_id], demands_dict[d_id]
            if s.get("latitude") and s.get("longitude") and d.get("latitude") and d.get("longitude"):
                folium.PolyLine(
                    locations=[(s["latitude"], s["longitude"]), (d["latitude"], d["longitude"])],
                    color="#2D6A4F",
                    weight=3,
                    opacity=0.7,
                    popup=f"<b>Match Compatibility: {match['confidence']}%</b><br>"
                          f"Saved: {match['carbon_saved_kg']:,} kg CO2e"
                ).add_to(m)
                
    st_folium(m, width="100%", height=450, returned_objects=[])
    
    st.markdown("---")
    
    # Graphs & Recent successful matches
    g_col1, g_col2 = st.columns([3, 2])
    
    with g_col1:
        st.subheader("📈 Carbon Savings Breakdown")
        if completed_tx:
            chart_df = pd.DataFrame(completed_tx)
            fig_carbon = px.bar(
                chart_df, 
                x="material", 
                y="carbon_saved_kg",
                color="carbon_saved_kg",
                labels={"material": "Material Type", "carbon_saved_kg": "Carbon Saved (kg CO2e)"},
                color_continuous_scale=["#A2B997", "#2D6A4F", "#134e3a"],
                text_auto='.0f'
            )
            fig_carbon.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                title_font=dict(size=14, color="#1E293B", family="Inter"),
                xaxis=dict(showgrid=False, color="#1E293B"),
                yaxis=dict(showgrid=True, color="#1E293B", gridcolor="#E2E8F0"),
                coloraxis_showscale=False
            )
            st.plotly_chart(fig_carbon, use_container_width=True)
        else:
            st.info("Record a transaction to populate analytics charts.")
            
    with g_col2:
        st.subheader("🔔 Recent Symbiosis Activity")
        for tx in reversed(st.session_state.transactions):
            status_color = "#2D6A4F" if tx["status"] == "Completed" else "#F59E0B"
            st.markdown(f"""
            <div style="background-color: #ffffff; padding: 1rem; border-radius: 8px; border: 1px solid #E2E8F0; margin-bottom: 0.75rem;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-weight: 700; color: #1E293B;">{tx['material']} Exchange</span>
                    <span style="font-size: 0.75rem; font-weight: 600; padding: 0.15rem 0.5rem; border-radius: 4px; background-color: {status_color}22; color: {status_color}; border: 1px solid {status_color}44;">{tx['status']}</span>
                </div>
                <div style="font-size: 0.85rem; color: #475569; margin-top: 0.25rem;">
                    🚚 <strong>From:</strong> {tx['supply_company']} &rarr; 🏭 <strong>To:</strong> {tx['demand_company']}
                </div>
                <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-top: 0.5rem; border-top: 1px dashed #E2E8F0; padding-top: 0.5rem; color: #64748B;">
                    <span>📦 Quantity: {tx['quantity']} {tx['unit']}</span>
                    <span>🌿 Saved: {tx['carbon_saved_kg']:,} kg CO2e</span>
                    <span>💰 Value: ${tx['value_exchanged']:,}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

# ---------------------------------------------------------
# Tab 2: Data Ingestion Tab ("Ingest Materials")
# ---------------------------------------------------------
with tab2:
    st.subheader("📥 Materials Ingestion Center")
    st.markdown("Ingest industrial supply and demands using manual forms or batch CSV uploaders.")
    
    col_i1, col_i2 = st.columns(2)
    
    # Form A: Manual Entry
    with col_i1:
        st.markdown("<div class='ingest-box-a'>", unsafe_allow_html=True)
        st.markdown("### 📝 Form A: Manual Ingestion")
        with st.form("manual_ingest_form", clear_on_submit=True):
            entry_type = st.radio("Posting Type", ["Waste Supply (Producer)", "Material Demand (Buyer)"])
            company = st.text_input("Company Name", placeholder="e.g. EcoFibers Corp")
            industry = st.selectbox("Industry Category", ["Textiles", "Construction", "Food Processing", "Chemicals", "Electronics", "Other"])
            material = st.text_input("Material Description", placeholder="e.g. Cardboard waste")
            quantity = st.number_input("Quantity (Tons)", min_value=0.1, value=10.0, step=0.1)
            location = st.text_input("City, State", placeholder="e.g. Austin, TX")
            
            col_lat, col_lon = st.columns(2)
            with col_lat:
                lat_in = st.number_input("Latitude (Optional)", value=0.0, format="%.4f", help="Leave 0.0 to auto-locate city name.")
            with col_lon:
                lon_in = st.number_input("Longitude (Optional)", value=0.0, format="%.4f", help="Leave 0.0 to auto-locate city name.")
                
            details = st.text_area("Specifications/Details", placeholder="Describe impurities, moisture context...")
            
            submit_manual = st.form_submit_button("Post Listing")
            if submit_manual:
                if not company or not material or not location:
                    st.error("Company Name, Material Description, and City, State are required fields.")
                else:
                    lat = lat_in if lat_in != 0.0 else get_lat_lon(location)[0]
                    lon = lon_in if lon_in != 0.0 else get_lat_lon(location)[1]
                    
                    new_record = {
                        "company": company,
                        "industry": industry,
                        "material": material,
                        "quantity": float(quantity),
                        "unit": "tons",
                        "city": location,
                        "latitude": lat,
                        "longitude": lon,
                        "details": details
                    }
                    
                    if "Supply" in entry_type:
                        new_record["id"] = f"S{len(st.session_state.supplies) + 1}"
                        st.session_state.supplies.append(new_record)
                        st.success(f"Published Supply Listing {new_record['id']} successfully!")
                    else:
                        new_record["id"] = f"D{len(st.session_state.demands) + 1}"
                        st.session_state.demands.append(new_record)
                        st.success(f"Published Demand Listing {new_record['id']} successfully!")
                        
                    trigger_matching_run(active_api_key)
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    # Form B: Bulk File Ingestion & Template Generator
    with col_i2:
        st.markdown("<div class='ingest-box-b'>", unsafe_allow_html=True)
        st.markdown("### 📂 Form B: Bulk Ingestion")
        st.markdown("Upload a CSV file matching the required columns to bulk ingest material supplies and demands.")
        
        # Fake Data Generator / Template Download
        col_gen, col_upload_label = st.columns([1, 1])
        with col_gen:
            if st.button("Generate Sample CSV Template", use_container_width=True):
                # Central Texas single region mock data
                sample_data = {
                    "Company Name": [
                        "Austin E-Recycling", 
                        "Round Rock Insulation", 
                        "San Marcos Composters", 
                        "Buda Coffee Roasters", 
                        "Bastrop Aggregates"
                    ],
                    "Type": ["Supply", "Demand", "Demand", "Supply", "Supply"],
                    "Industry": ["Electronics", "Construction", "Food Processing", "Food Processing", "Construction"],
                    "Material Type": [
                        "Non-functional fiberglass PCB substrates", 
                        "Raw cellulosic fibers", 
                        "Nitrogen-rich organic waste", 
                        "Spent coffee grounds", 
                        "Crushed concrete aggregates"
                    ],
                    "Quantity (Tons)": [2.5, 3.0, 15.0, 12.0, 45.0],
                    "City": ["Austin, TX", "Round Rock, TX", "San Marcos, TX", "Buda, TX", "Bastrop, TX"],
                    "Latitude": [30.2672, 30.5083, 29.8833, 30.0841, 30.1105],
                    "Longitude": [-97.7431, -97.6789, -97.9414, -97.8436, -97.3153]
                }
                sample_df = pd.DataFrame(sample_data)
                
                # Convert to CSV bytes
                csv_buffer = io.StringIO()
                sample_df.to_csv(csv_buffer, index=False)
                csv_bytes = csv_buffer.getvalue()
                
                st.download_button(
                    label="📥 Download mock_data.csv",
                    data=csv_bytes,
                    file_name="mock_data.csv",
                    mime="text/csv",
                    use_container_width=True
                )
                st.success("Mock Data CSV template successfully generated!")
        
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("Upload Bulk Material File (CSV)", type=["csv"])
        if uploaded_file is not None:
            try:
                df = pd.read_csv(uploaded_file)
                
                # Clean headers
                df.columns = [c.strip() for c in df.columns]
                
                expected_cols = [
                    "Company Name", "Type", "Industry", "Material Type", 
                    "Quantity (Tons)", "City", "Latitude", "Longitude"
                ]
                
                missing = [c for c in expected_cols if c not in df.columns]
                
                if missing:
                    st.error(f"Missing required columns in CSV: {', '.join(missing)}")
                else:
                    new_supplies = []
                    new_demands = []
                    
                    for _, row in df.iterrows():
                        row_type = str(row["Type"]).strip().lower()
                        lat_val = row["Latitude"]
                        lon_val = row["Longitude"]
                        
                        if pd.isna(lat_val) or pd.isna(lon_val) or float(lat_val) == 0.0:
                            lat, lon = get_lat_lon(str(row["City"]))
                        else:
                            lat, lon = float(lat_val), float(lon_val)
                            
                        record = {
                            "company": str(row["Company Name"]),
                            "industry": str(row["Industry"]),
                            "material": str(row["Material Type"]),
                            "quantity": float(row["Quantity (Tons)"]),
                            "unit": "tons",
                            "city": str(row["City"]),
                            "latitude": lat,
                            "longitude": lon,
                            "details": "Bulk Ingested Listing"
                        }
                        
                        if "supply" in row_type:
                            record["id"] = f"S{len(st.session_state.supplies) + len(new_supplies) + 1}"
                            new_supplies.append(record)
                        elif "demand" in row_type:
                            record["id"] = f"D{len(st.session_state.demands) + len(new_demands) + 1}"
                            new_demands.append(record)
                            
                    if new_supplies:
                        st.session_state.supplies.extend(new_supplies)
                    if new_demands:
                        st.session_state.demands.extend(new_demands)
                        
                    total_loaded = len(new_supplies) + len(new_demands)
                    if total_loaded > 0:
                        st.success(f"📥 Successfully ingested {total_loaded} records ({len(new_supplies)} supplies, {len(new_demands)} demands)!")
                        trigger_matching_run(active_api_key)
                        st.rerun()
                    else:
                        st.warning("No valid records found in uploader. Ensure 'Type' column contains 'Supply' or 'Demand'.")
            except Exception as e:
                st.error(f"Error reading file: {e}")
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Table Ledger
    st.subheader("📂 Active Symbiosis Ledgers")
    table_supplies, table_demands = st.tabs(["Active Waste Supplies (Producers)", "Active Material Demands (Buyers)"])
    
    with table_supplies:
        supp_df = pd.DataFrame(st.session_state.supplies)
        st.dataframe(
            supp_df[["id", "company", "industry", "material", "quantity", "city", "latitude", "longitude"]].rename(columns={
                "company": "Company Name", "industry": "Industry", "material": "Material Type", 
                "quantity": "Quantity (Tons)", "city": "City", "latitude": "Latitude", "longitude": "Longitude"
            }), 
            use_container_width=True, hide_index=True
        )
        
    with table_demands:
        dem_df = pd.DataFrame(st.session_state.demands)
        st.dataframe(
            dem_df[["id", "company", "industry", "material", "quantity", "city", "latitude", "longitude"]].rename(columns={
                "company": "Company Name", "industry": "Industry", "material": "Material Type", 
                "quantity": "Quantity (Tons)", "city": "City", "latitude": "Latitude", "longitude": "Longitude"
            }), 
            use_container_width=True, hide_index=True
        )

# ---------------------------------------------------------
# Tab 3: The AI Matchmaking Engine Tab ("Find Matches")
# ---------------------------------------------------------
with tab3:
    st.subheader("🧠 Circular Symbiosis Compatibilities")
    st.markdown("Multi-agent evaluation of industrial material matches, local shipping distances, and carbon offset calculations.")
    
    calc_time = st.session_state.last_calculated if st.session_state.last_calculated else "Never"
    engine_name = "Gemini AI Multi-Agent Core"
    st.markdown(f"""
    <div style="font-size: 0.85rem; color: #64748B; margin-bottom: 1.5rem; background-color: #E8F0EB; padding: 0.5rem 1rem; border-radius: 6px; display: inline-block; border: 1px solid #A9C3B4;">
        ⚙️ <strong>Orchestration Algorithm:</strong> {engine_name} | 🕒 <strong>Last Calculated:</strong> {calc_time}
    </div>
    """, unsafe_allow_html=True)
    
    if not st.session_state.matches:
        st.info("No compatibility matches found. Try ingesting new material listings.")
    else:
        supplies_dict = {s["id"]: s for s in st.session_state.supplies}
        demands_dict = {d["id"]: d for d in st.session_state.demands}
        
        for idx, match in enumerate(st.session_state.matches):
            s_id, d_id = match["supply_id"], match["demand_id"]
            if s_id not in supplies_dict or d_id not in demands_dict:
                continue
                
            s, d = supplies_dict[s_id], demands_dict[d_id]
            confidence = match["confidence"]
            exp = match["explanation"]
            dist = match.get("local_distance_miles", 0)
            diverted_t = match.get("landfill_diverted_tons", 0)
            saved_co2 = match.get("carbon_saved_kg", 0)
            comp_text = match.get("comparison_text", "")
            
            col_m1, col_m2 = st.columns([3, 1])
            
            with col_m1:
                st.markdown(f"""
                <div class="match-container">
                    <div class="match-header">
                        <span class="match-title">♻️ {s['material']} &rarr; 🏭 {d['material']}</span>
                        <span class="confidence-badge">{confidence}% Compatibility</span>
                    </div>
                    <div style="font-size: 0.9rem; color: #1E293B; margin-bottom: 0.8rem; line-height: 1.5;">
                        <strong>Synthesised Path:</strong> {exp}
                    </div>
                    <div style="background-color: #F8FAF9; border-radius: 8px; padding: 0.75rem 1rem; border: 1px dashed #A9C3B4; margin-top: 1rem;">
                        <span style="font-size: 0.75rem; font-weight: 700; color: #2D6A4F; text-transform: uppercase;">🌿 Impact Calculator Scorecard</span>
                        <p style="font-size: 0.85rem; color: #4A5D4E; margin: 0.25rem 0 0 0;">{comp_text}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
            with col_m2:
                st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
                
                exchanged_qty_t = min(s["quantity"], d["quantity"])
                
                st.markdown(f"""
                <div style="background-color: #ffffff; border: 1px solid #E2E8F0; padding: 1rem; border-radius: 10px; text-align: center;">
                    <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; text-transform: uppercase;">Logistics Estimate</div>
                    <div style="font-size: 1.1rem; font-weight: 700; color: #1E293B; margin-top: 0.25rem;">📍 {dist} miles</div>
                    <div style="font-size: 0.75rem; color: #8EA885; font-weight: 500; margin-top: 0.1rem;">Supply: {s['city']} | Demand: {d['city']}</div>
                    <div style="height: 15px;"></div>
                """, unsafe_allow_html=True)
                
                btn_key = f"transact_match_{s_id}_{d_id}_{idx}"
                if st.button("Initiate Symbiosis", key=btn_key, use_container_width=True):
                    rate = 100.0
                    s_mat_l = s['material'].lower()
                    if "cotton" in s_mat_l or "textile" in s_mat_l:
                        rate = 1700.0
                    elif "coffee" in s_mat_l or "organic" in s_mat_l:
                        rate = 360.0
                    elif "concrete" in s_mat_l:
                        rate = 120.0
                    elif "gypsum" in s_mat_l:
                        rate = 220.0
                    elif "fiberglass" in s_mat_l:
                        rate = 1960.0
                        
                    value_exchanged = exchanged_qty_t * rate
                    tx_id = f"TX{len(st.session_state.transactions) + 101}"
                    new_tx = {
                        "id": tx_id,
                        "supply_company": s["company"],
                        "demand_company": d["company"],
                        "material": s["material"],
                        "quantity": round(exchanged_qty_t, 2),
                        "unit": "tons",
                        "carbon_saved_kg": saved_co2,
                        "value_exchanged": round(value_exchanged, 2),
                        "date": time.strftime("%Y-%m-%d"),
                        "status": "Contract Signed"
                    }
                    st.session_state.transactions.append(new_tx)
                    
                    st.balloons()
                    st.success(f"🎉 Success! Contract {tx_id} created between {s['company']} and {d['company']}.")
                    time.sleep(1)
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)
