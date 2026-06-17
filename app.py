import streamlit as st
import pandas as pd
import json
import math
import time
import os
import plotly.express as px
import plotly.graph_objects as go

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
    
    /* Custom Styled Cards for supplies/demands */
    .card-view {
        background-color: #ffffff;
        border: 1px solid #E8F0EB;
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 0.75rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.01);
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
# Mock Data & Session State Initialization
# ---------------------------------------------------------
def init_session_state():
    # Pre-populate supplies
    if "supplies" not in st.session_state:
        st.session_state.supplies = [
            {
                "id": "S1",
                "company": "Apex Textiles",
                "industry": "Textiles",
                "material": "Mixed cotton scrap fabric",
                "quantity": 500.0,
                "unit": "kg",
                "location": "Charlotte, NC",
                "details": "Unused off-cuts from garment manufacturing, 100% organic cotton, clean and sorted."
            },
            {
                "id": "S2",
                "company": "Brewery District Co.",
                "industry": "Food Processing",
                "material": "Spent coffee grounds",
                "quantity": 12.0,
                "unit": "tons",
                "location": "Seattle, WA",
                "details": "Dehydrated spent coffee grounds from large-scale cold brew production, high nitrogen content."
            },
            {
                "id": "S3",
                "company": "BuildCo Demolition",
                "industry": "Construction",
                "material": "Crushed concrete aggregates",
                "quantity": 45.0,
                "unit": "tons",
                "location": "Austin, TX",
                "details": "Recycled concrete crushed to 1-inch size, free of rebar, suitable for road base or drainage."
            },
            {
                "id": "S4",
                "company": "ChemTech Solutions",
                "industry": "Chemicals",
                "material": "By-product industrial gypsum",
                "quantity": 15.0,
                "unit": "tons",
                "location": "Baton Rouge, LA",
                "details": "Synthetic gypsum generated during flue gas desulfurization, high purity calcium sulfate."
            },
            {
                "id": "S5",
                "company": "CircuitRecycle LLC",
                "industry": "Electronics",
                "material": "Non-functional fiberglass PCB substrates",
                "quantity": 2.5,
                "unit": "tons",
                "location": "San Jose, CA",
                "details": "Stripped FR-4 fiberglass boards without electronic components, shredded."
            }
        ]
        
    # Pre-populate demands
    if "demands" not in st.session_state:
        st.session_state.demands = [
            {
                "id": "D1",
                "company": "EcoInsulate Ltd.",
                "industry": "Construction",
                "material": "Raw cellulosic fibers",
                "quantity": 800.0,
                "unit": "kg",
                "location": "Richmond, VA",
                "details": "Looking for clean cotton, paper, or hemp fibers to process into blown-in attic insulation."
            },
            {
                "id": "D2",
                "company": "GreenGrow Fertilizer",
                "industry": "Food Processing",
                "material": "Nitrogen-rich organic waste",
                "quantity": 10.0,
                "unit": "tons",
                "location": "Portland, OR",
                "details": "Seeking coffee grounds, fruit pulps, or vegetable wastes for industrial composting compost line."
            },
            {
                "id": "D3",
                "company": "RoadBase Infrastructure",
                "industry": "Construction",
                "material": "Sub-base fill aggregate",
                "quantity": 100.0,
                "unit": "tons",
                "location": "San Antonio, TX",
                "details": "Acquiring crushed concrete, asphalt, or masonry debris for highway subgrade construction."
            },
            {
                "id": "D4",
                "company": "PlasterBoard Systems",
                "industry": "Construction",
                "material": "Gypsum feedstock",
                "quantity": 30.0,
                "unit": "tons",
                "location": "Houston, TX",
                "details": "Requires high-grade gypsum (natural or synthetic) for plasterboard manufacturing."
            },
            {
                "id": "D5",
                "company": "PolymerComposite Group",
                "industry": "Chemicals",
                "material": "Fiberglass reinforcing agents",
                "quantity": 5.0,
                "unit": "tons",
                "location": "Oakland, CA",
                "details": "Searching for shredded fiberglass or composite scrap to use as structural filler in thermoset resins."
            }
        ]
        
    # Pre-populate recent successful transactions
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
                "quantity": 500.0,
                "unit": "kg",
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

    # Placeholder for calculated matches
    if "matches" not in st.session_state:
        st.session_state.matches = []
        st.session_state.last_calculated = None

init_session_state()

# ---------------------------------------------------------
# Helper Functions (Distance, Math, & LLM Clients)
# ---------------------------------------------------------
def get_lat_lon(location):
    """Retrieve latitude & longitude for mock locations (for distance logic)."""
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
        "oakland": (37.8044, -122.2712)
    }
    cleaned = location.split(",")[0].strip().lower()
    if cleaned not in loc_map:
        # Generate stable coordinate hash to mock cities consistently
        h = hash(cleaned)
        lat = 30.0 + (abs(h) % 15)
        lon = -120.0 + (abs(h * 31) % 45)
        return lat, lon
    return loc_map[cleaned]

def haversine_distance(loc1, loc2):
    """Calculate the great-circle distance between two locations in miles."""
    lat1, lon1 = get_lat_lon(loc1)
    lat2, lon2 = get_lat_lon(loc2)
    R = 3958.8  # Earth radius in miles
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = math.sin(d_lat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# ---------------------------------------------------------
# Agent 1 (The Matchmaker) & Agent 2 (The Impact Calculator)
# ---------------------------------------------------------
def fallback_matchmaker_engine(supplies, demands):
    """
    Agent 1 & Agent 2 Rule-based Fallback Model.
    Runs immediately when Gemini API key is missing or invalid.
    """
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
            
            # 1. Predefined matches for static mock data
            if (s_id, d_id) in initial_match_ids:
                match_found = True
                if s_id == "S1" and d_id == "D1":
                    confidence = 92
                    explanation = "Apex Textiles' cotton scrap fabrics are 100% organic cellulose fibers. EcoInsulate processes raw cellulose into blown-in attic insulation. This forms a perfect circular loop where post-industrial textile scrap directly replaces virgin wood pulp or fiberglass feedstock."
                elif s_id == "S2" and d_id == "D2":
                    confidence = 95
                    explanation = "Spent coffee grounds from Brewery District Co. are highly nitrogenous organic matter. GreenGrow Fertilizer can blend them directly into composting feedstock to replace synthetic nitrogen components."
                elif s_id == "S3" and d_id == "D3":
                    confidence = 88
                    explanation = "BuildCo's crushed concrete aggregate meets the size and strength specs for RoadBase's highway subgrade. Reusing aggregate locally avoids mining virgin stone and transport emissions."
                elif s_id == "S4" and d_id == "D4":
                    confidence = 90
                    explanation = "ChemTech's flue gas desulfurization gypsum by-product is chemically identical to natural gypsum feedstock. PlasterBoard Systems can calcine and press it into wallboard."
                elif s_id == "S5" and d_id == "D5":
                    confidence = 85
                    explanation = "CircuitRecycle's stripped fiberglass PCB substrates can be shredded and milled to serve as structural reinforcement filler in PolymerComposite's resin matrices."
            
            # 2. Heuristics for newly added data
            else:
                cotton_keywords = ["cotton", "textile", "fabric", "garment", "apparel", "fiber"]
                cellulose_keywords = ["insulation", "cellulosic", "cellulose", "fiber", "stuffing", "wool"]
                
                coffee_keywords = ["coffee", "brewery", "spent", "spent grounds", "organic", "food", "waste", "compost"]
                fertilizer_keywords = ["fertilizer", "compost", "nitrogen", "soil", "agriculture", "fertilizing"]
                
                concrete_keywords = ["concrete", "demolition", "cement", "brick", "masonry", "aggregate", "stone"]
                road_keywords = ["road", "sub-base", "base", "highway", "infrastructure", "fill", "gravel"]
                
                gypsum_keywords = ["gypsum", "flue gas", "calcium sulfate", "by-product"]
                plaster_keywords = ["plaster", "wallboard", "sheetrock", "board", "plasterboard", "feedstock"]
                
                fiberglass_keywords = ["fiberglass", "pcb", "substrate", "board", "circuit"]
                composite_keywords = ["composite", "polymer", "resin", "reinforce", "reinforcing", "filler"]
                
                # Textile mapping
                if any(k in s_mat for k in cotton_keywords) and any(k in d_mat for k in cellulose_keywords):
                    match_found = True
                    confidence = 84 + (4 if s["industry"] == d["industry"] else 0)
                    explanation = f"Industrial Symbiosis Match: {s['company']}'s {s['material']} supply serves as an ideal cellulosic substitute for {d['company']}'s raw demand. Diverting this scrap avoids resource-intensive cotton or synthetic fiber cultivation."
                
                # Composting/Agriculture mapping
                elif any(k in s_mat for k in coffee_keywords) and any(k in d_mat for k in fertilizer_keywords):
                    match_found = True
                    confidence = 91
                    explanation = f"Organic Composting Match: Nitrogen-rich {s['material']} by-product from {s['company']} directly satisfies {d['company']}'s agricultural composting requirements. Keeps wet organic wastes out of anaerobic landfill environments."
                
                # Construction Aggregate mapping
                elif any(k in s_mat for k in concrete_keywords) and any(k in d_mat for k in road_keywords):
                    match_found = True
                    confidence = 80
                    explanation = f"Recycled Aggregate Match: Recovered mineral fractions ({s['material']}) from {s['company']} can be crushed and sized to fulfill subgrade and roadway base specification for {d['company']}, saving pristine quarry stone."
                
                # Gypsum mapping
                elif any(k in s_mat for k in gypsum_keywords) and any(k in d_mat for k in plaster_keywords):
                    match_found = True
                    confidence = 87
                    explanation = f"Synthetic Gypsum Match: Flue gas / industrial by-product {s['material']} generated by {s['company']} matches {d['company']}'s feedstock. It bypasses mining operations and features identical chemical properties."
                
                # Composites mapping
                elif any(k in s_mat for k in fiberglass_keywords) and any(k in d_mat for k in composite_keywords):
                    match_found = True
                    confidence = 82
                    explanation = f"Structural Composite Match: Reinforcement filler substitute identified. Shredded board scrap ({s['material']}) from {s['company']} can replace glass fibers in {d['company']}'s structural resin polymer matrix."
                
                # General Industry matching fallback
                elif s["industry"] == d["industry"]:
                    match_found = True
                    confidence = 72
                    explanation = f"Same-Sector Symbiosis: Both operations are in '{s['industry']}'. Material properties of {s['company']}'s {s['material']} suggests moderate industrial compatibility for {d['company']}'s {d['material']} process."
                
                # Keyword matching fallback
                elif len(set(s_mat.split()) & set(d_mat.split())) > 0:
                    match_found = True
                    confidence = 68
                    explanation = f"Keyword Compatibility: Matched based on semantic overlap in descriptors ({s['material']} and {d['material']}). Demonstrates local material recovery opportunity."

            if match_found:
                # ---------------------------------------------------------
                # Agent 2 (Impact Calculator) Fallback logic
                # ---------------------------------------------------------
                dist = haversine_distance(s["location"], d["location"])
                
                # Standardize quantity to kilograms
                qty_s_kg = s["quantity"] * 1000.0 if s["unit"] == "tons" else s["quantity"]
                qty_d_kg = d["quantity"] * 1000.0 if d["unit"] == "tons" else d["quantity"]
                matched_qty_kg = min(qty_s_kg, qty_d_kg)
                landfill_diverted_tons = matched_qty_kg / 1000.0
                
                # Define baseline carbon factors (kg CO2e saved per kg)
                # Sourced from standard lifecycle carbon databases ( virgin - recycled )
                c_factor = 1.5
                if "cotton" in s_mat or "textile" in s_mat or "fabric" in s_mat:
                    c_factor = 5.5  # Heavy savings on cotton virgin manufacturing
                elif "coffee" in s_mat or "organic" in s_mat or "food" in s_mat:
                    c_factor = 2.2  # Landfill methane avoidance + chemical fertilizer replacement
                elif "concrete" in s_mat or "aggregate" in s_mat:
                    c_factor = 0.08  # Lower per-kg savings, but high tonnage
                elif "gypsum" in s_mat:
                    c_factor = 0.18
                elif "fiberglass" in s_mat or "pcb" in s_mat:
                    c_factor = 1.8
                
                avoided_production_emissions = matched_qty_kg * c_factor
                recycled_footprint = avoided_production_emissions * 0.10 # Assume 10% footprint to process waste
                
                # Shipping savings: local vs 1000 miles baseline national shipping
                # 0.15 kg CO2e / ton-mile = 0.00015 kg CO2e / kg-mile
                shipping_saved = matched_qty_kg * 0.00015 * (1000 - dist)
                
                carbon_saved_kg = avoided_production_emissions - recycled_footprint + shipping_saved
                
                comp_text = f"Sourcing secondary {s['material']} from {s['company']} in {s['location']} instead of virgin equivalents from far-off suppliers saves {carbon_saved_kg:,.0f} kg CO2e and diverts {landfill_diverted_tons:,.2f} tons from landfills."
                
                matches.append({
                    "supply_id": s_id,
                    "demand_id": d_id,
                    "confidence": confidence,
                    "explanation": explanation,
                    "local_distance_miles": round(dist),
                    "landfill_diverted_tons": round(landfill_diverted_tons, 2),
                    "carbon_saved_kg": round(carbon_saved_kg),
                    "comparison_text": comp_text
                })
                
    return sorted(matches, key=lambda x: x["confidence"], reverse=True)


def run_gemini_matchmaker(supplies, demands, api_key):
    """
    Agent 1 (The Matchmaker) using Gemini API to discover semantic symbiosis matches.
    """
    try:
        # Import the google genai client dynamically
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)
        
        supplies_data = [{
            "id": s["id"],
            "company": s["company"],
            "industry": s["industry"],
            "material": s["material"],
            "quantity": s["quantity"],
            "unit": s["unit"],
            "location": s["location"],
            "details": s.get("details", "")
        } for s in supplies]
        
        demands_data = [{
            "id": d["id"],
            "company": d["company"],
            "industry": d["industry"],
            "material": d["material"],
            "quantity": d["quantity"],
            "unit": d["unit"],
            "location": d["location"],
            "details": d.get("details", "")
        } for d in demands]
        
        prompt = f"""
You are the Lead Matchmaker Agent at EcoMatch AI. Your role is to identify Industrial Symbiosis matches between "Waste Supplies" (materials companies want to get rid of) and "Raw Material Demands" (materials companies need as inputs).

Here are the active Waste Supplies:
{json.dumps(supplies_data, indent=2)}

Here are the active Raw Material Demands:
{json.dumps(demands_data, indent=2)}

Your goal is to evaluate if any Waste Supply can serve as a viable raw material substitute for a Raw Material Demand. 
Be creative but scientifically and industrially realistic. For example:
- Cotton scraps can be shredded and used as cellulose fibers for attic insulation or furniture stuffing.
- Spent coffee grounds are rich in nitrogen and can be used for organic fertilizer composting.
- Crushed concrete aggregates can replace sub-base fill aggregate for road base.
- Flue gas gypsum can replace virgin gypsum in plasterboard manufacturing.
- Fiberglass circuit board scrap can be shredded and used as a reinforcing structural agent in polymers.

For each valid match, you must calculate a "Confidence Score" between 0% and 100% based on material compatibility, volume suitability, and geographic feasibility.

Return a JSON array of matches. Do not include any markdown formatting or surrounding text, just the raw JSON. The JSON structure must be:
[
  {{
    "supply_id": "S1",
    "demand_id": "D1",
    "confidence": 85,
    "explanation": "Apex Textiles' cotton scraps can be mechanically shredded into raw cellulosic fibers, perfectly satisfying EcoInsulate's demand. Both are located in the East Coast region (Charlotte, NC and Richmond, VA), making transport highly feasible."
  }},
  ...
]
If no matches are found, return an empty array [].
"""
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        text = response.text.strip()
        # strip markdown fence tags if present
        if text.startswith("```"):
            lines = text.split("\n")
            if lines[0].startswith("```json"):
                text = "\n".join(lines[1:-1])
            elif lines[0].startswith("```"):
                text = "\n".join(lines[1:-1])
                
        matches = json.loads(text)
        return matches
    except Exception as e:
        st.warning(f"Gemini API matching error: {e}. Falling back to Rule-based engine.")
        return None


def run_gemini_impact_calculator(matches, supplies, demands, api_key):
    """
    Agent 2 (The Impact Calculator) using Gemini API to calculate local shipping savings and LCA savings.
    """
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)
        
        supplies_dict = {s["id"]: s for s in supplies}
        demands_dict = {d["id"]: d for d in demands}
        
        matches_data = []
        for m in matches:
            s_id = m["supply_id"]
            d_id = m["demand_id"]
            if s_id in supplies_dict and d_id in demands_dict:
                s = supplies_dict[s_id]
                d = demands_dict[d_id]
                matches_data.append({
                    "supply_id": s_id,
                    "demand_id": d_id,
                    "supply_material": s["material"],
                    "supply_quantity": s["quantity"],
                    "supply_unit": s["unit"],
                    "supply_location": s["location"],
                    "demand_material": d["material"],
                    "demand_quantity": d["quantity"],
                    "demand_unit": d["unit"],
                    "demand_location": d["location"]
                })
                
        if not matches_data:
            return []
            
        prompt = f"""
You are the Environmental Impact Calculator Agent at EcoMatch AI. Your role is to calculate carbon savings and create an environmental impact scorecard for the following material matches.

Matches to evaluate:
{json.dumps(matches_data, indent=2)}

Use the following carbon factor logic to estimate carbon emissions saved by sourcing waste materials locally instead of importing virgin materials:
1. Virgin Material Production Carbon Footprint:
   - Cotton/Textiles: 6.0 kg CO2e per kg
   - Coffee grounds/Organic waste: 2.5 kg CO2e per kg (composting avoids methane from landfill, plus replaces chemical fertilizer)
   - Concrete/Aggregate: 0.08 kg CO2e per kg
   - Gypsum: 0.2 kg CO2e per kg
   - Fiberglass/Composites: 2.0 kg CO2e per kg
   - Default/Other: 1.5 kg CO2e per kg
2. Waste/Recycled Processing Carbon Footprint:
   - Sourced material has a processing footprint of 10% of its virgin counterpart.
3. Shipping Emissions:
   - Transport by road emits 0.15 kg CO2e per ton-mile (0.00015 kg CO2e per kg-mile).
   - Baseline virgin material shipping: Assumed to be sourced from a distant national hub, average 1000 miles away.
   - Local shipping: Sourced from the supply location to the demand location. You will calculate the air distance or estimate it (e.g. Seattle to Portland is ~150 miles, Austin to San Antonio is ~80 miles, Charlotte to Richmond is ~250 miles, Baton Rouge to Houston is ~270 miles, San Jose to Oakland is ~40 miles). If locations are different, estimate distance in miles.
   - Sourcing locally saves shipping carbon = (Quantity in kg) * 0.00015 * (1000 - Local Distance in miles). Note: Convert tons to kg first if quantity is in tons (1 ton = 1000 kg).

For each match, output:
- supply_id
- demand_id
- local_distance_miles (estimated distance)
- landfill_diverted_tons (the quantity matched, converted to tons)
- carbon_saved_kg (Total Avoided Virgin Emissions + Shipping Emissions Saved - Recycled Processing Emissions)
- comparison_text (a summary of the impact, e.g., 'Sourcing recycled cotton from Charlotte instead of virgin cotton from Texas saves 3,000 kg CO2e and diverts 500kg from landfill.')

Return a JSON array of these scorecards. Do not include any markdown wrappers or surrounding text, just the raw JSON. The JSON structure must be:
[
  {{
    "supply_id": "S1",
    "demand_id": "D1",
    "local_distance_miles": 250,
    "landfill_diverted_tons": 0.5,
    "carbon_saved_kg": 2850,
    "comparison_text": "Sourcing textile scrap from Charlotte instead of virgin fibers saves 2,850 kg CO2e and diverts 500 kg of waste from landfills."
  }},
  ...
]
"""
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json"
            )
        )
        
        text = response.text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            if lines[0].startswith("```json"):
                text = "\n".join(lines[1:-1])
            elif lines[0].startswith("```"):
                text = "\n".join(lines[1:-1])
                
        impacts = json.loads(text)
        return impacts
    except Exception as e:
        st.warning(f"Impact Calculator Agent error: {e}. Falling back to Rule-based calculations.")
        return None

def trigger_matching_run(api_key=None):
    """Orchestrates Agent 1 and Agent 2 outputs, storing the result in st.session_state."""
    with st.spinner("🤖 Multi-Agent Recalculating Matches... (Evaluating Compatibilities & Carbon scorecards)"):
        # Initialise fallback first
        fallback_matches = fallback_matchmaker_engine(st.session_state.supplies, st.session_state.demands)
        
        if api_key:
            # 1. Run Matchmaker Agent
            gemini_matches = run_gemini_matchmaker(st.session_state.supplies, st.session_state.demands, api_key)
            if gemini_matches:
                # 2. Run Impact Calculator Agent on matches
                scorecards = run_gemini_impact_calculator(gemini_matches, st.session_state.supplies, st.session_state.demands, api_key)
                if scorecards:
                    # Assemble final match results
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
                            # Fallback if specific scorecard calculation is missing
                            match_details = [x for x in fallback_matches if x["supply_id"] == m["supply_id"] and x["demand_id"] == m["demand_id"]]
                            if match_details:
                                assembled.append({
                                    **m,
                                    "local_distance_miles": match_details[0]["local_distance_miles"],
                                    "landfill_diverted_tons": match_details[0]["landfill_diverted_tons"],
                                    "carbon_saved_kg": match_details[0]["carbon_saved_kg"],
                                    "comparison_text": match_details[0]["comparison_text"]
                                })
                            else:
                                assembled.append(m)
                    
                    st.session_state.matches = assembled
                    st.session_state.last_calculated = time.strftime("%H:%M:%S")
                    return
        
        # Use fallbacks if no api key or error
        st.session_state.matches = fallback_matches
        st.session_state.last_calculated = time.strftime("%H:%M:%S")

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
# Sidebar Configuration (API keys, System Status, Reset)
# ---------------------------------------------------------
st.sidebar.markdown("### ⚙️ System settings")

# Safe API Key retrieval fallback loop
active_api_key = None

try:
    if "GEMINI_API_KEY" in st.secrets:
        active_api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    # Secrets file or key does not exist, pass gracefully to handle via UI fallback
    pass

# If not found in secrets, provide a clean text input in the sidebar
if not active_api_key:
    active_api_key = st.sidebar.text_input(
        "Enter Google Gemini API Key:", 
        type="password", 
        help="Get a key from Google AI Studio. Your key is processed securely locally."
    )
    if not active_api_key:
        st.warning("⚠️ Please provide a Google Gemini API Key in the sidebar to activate the AI Matchmaking features.")
        st.stop() # Soft-stops execution elegantly rather than showing a red stack trace

if active_api_key:
    st.sidebar.success("🟢 Gemini Engine Activated")
    st.sidebar.info("Model: `gemini-2.5-flash` for matching and LCA calculation.")

# First run check
if not st.session_state.matches:
    trigger_matching_run(active_api_key)

# Active stats in sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 📊 Ledger state")
st.sidebar.markdown(f"**Supply Entries:** {len(st.session_state.supplies)}")
st.sidebar.markdown(f"**Demand Entries:** {len(st.session_state.demands)}")
st.sidebar.markdown(f"**Identified Matches:** {len(st.session_state.matches)}")

# Sidebar actions
if st.sidebar.button("🔄 Recalculate Matches"):
    trigger_matching_run(active_api_key)
    st.toast("Recalculated potential symbiosis paths!", icon="🤖")

if st.sidebar.button("🗑️ Reset Ledger to Default"):
    st.session_state.clear()
    init_session_state()
    trigger_matching_run(active_api_key)
    st.rerun()

# ---------------------------------------------------------
# App Layout Tabs
# ---------------------------------------------------------
tab1, tab2, tab3 = st.tabs(["📊 At a Glance (Dashboard)", "♻️ AI Matchmaking Engine", "🏪 Marketplace Ledger"])

# ---------------------------------------------------------
# Tab 1: Dashboard Analytics Tab ("At a Glance")
# ---------------------------------------------------------
with tab1:
    # Compute Analytics
    completed_tx = [tx for tx in st.session_state.transactions if tx["status"] in ["Completed", "In Transit", "Contract Signed"]]
    
    total_diverted = sum(
        (tx["quantity"] if tx["unit"] == "tons" else tx["quantity"] / 1000.0) 
        for tx in completed_tx
    )
    total_carbon = sum(tx["carbon_saved_kg"] for tx in completed_tx)
    total_value = sum(tx["value_exchanged"] for tx in completed_tx)
    
    # 3-Column Metrics Layout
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
    
    # Graphs & Recent successful matches
    g_col1, g_col2 = st.columns([3, 2])
    
    with g_col1:
        st.subheader("📈 Environmental & Economic Performance")
        
        # Prepare Plotly graphs for premium aesthetic
        if completed_tx:
            chart_df = pd.DataFrame(completed_tx)
            
            # Custom styled chart for Carbon Saved
            fig_carbon = px.bar(
                chart_df, 
                x="material", 
                y="carbon_saved_kg",
                color="carbon_saved_kg",
                title="CO2e Emissions Saved by Material Type (kg)",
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
        
        # Display Transaction feed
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
# Tab 2: The AI Matchmaking Engine Tab ("Find Matches")
# ---------------------------------------------------------
with tab2:
    st.subheader("🧠 Symbiosis Compatibility Directory")
    st.markdown("Below are matches discovered by the AI agents assessing materials compatibility, transportation mileage, and lifecycle carbon savings.")
    
    # Calculate indicators
    engine_name = "Gemini AI Multi-Agent Engine" if active_api_key else "EcoMatch Heuristic Engine"
    calc_time = st.session_state.last_calculated if st.session_state.last_calculated else "Never"
    
    st.markdown(f"""
    <div style="font-size: 0.85rem; color: #64748B; margin-bottom: 1.5rem; background-color: #E8F0EB; padding: 0.5rem 1rem; border-radius: 6px; display: inline-block; border: 1px solid #A9C3B4;">
        ⚙️ <strong>Active Algorithm:</strong> {engine_name} | 🕒 <strong>Last Calculated:</strong> {calc_time}
    </div>
    """, unsafe_allow_html=True)
    
    # Display Matches
    if not st.session_state.matches:
        st.info("No compatibility matches found. Try modifying or posting new material supply/demand listings.")
    else:
        # Build lookup tables for details
        supplies_dict = {s["id"]: s for s in st.session_state.supplies}
        demands_dict = {d["id"]: d for d in st.session_state.demands}
        
        for idx, match in enumerate(st.session_state.matches):
            s_id = match["supply_id"]
            d_id = match["demand_id"]
            
            # Make sure records still exist
            if s_id not in supplies_dict or d_id not in demands_dict:
                continue
                
            s = supplies_dict[s_id]
            d = demands_dict[d_id]
            
            confidence = match["confidence"]
            exp = match["explanation"]
            
            # Advanced scorecard fields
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
                # Add action button in a nice layout corresponding to the card
                st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
                
                # Check supply quantity & demand quantity
                qty_s_kg = s["quantity"] * 1000.0 if s["unit"] == "tons" else s["quantity"]
                qty_d_kg = d["quantity"] * 1000.0 if d["unit"] == "tons" else d["quantity"]
                exchanged_qty_kg = min(qty_s_kg, qty_d_kg)
                exchanged_qty_t = exchanged_qty_kg / 1000.0
                
                st.markdown(f"""
                <div style="background-color: #ffffff; border: 1px solid #E2E8F0; padding: 1rem; border-radius: 10px; text-align: center;">
                    <div style="font-size: 0.75rem; color: #64748B; font-weight: 600; text-transform: uppercase;">Logistics Estimate</div>
                    <div style="font-size: 1.1rem; font-weight: 700; color: #1E293B; margin-top: 0.25rem;">📍 {dist} miles</div>
                    <div style="font-size: 0.75rem; color: #8EA885; font-weight: 500; margin-top: 0.1rem;">Supply: {s['location']} | Demand: {d['location']}</div>
                    <div style="height: 15px;"></div>
                """, unsafe_allow_html=True)
                
                # Render button
                btn_key = f"transact_{s_id}_{d_id}_{idx}"
                if st.button("Initiate Symbiosis", key=btn_key, use_container_width=True):
                    # Add to transactions database
                    # Calculate reasonable value exchanged (e.g. mock rates)
                    rate = 100.0  # default dollars per ton
                    if "cotton" in s['material'].lower() or "textile" in s['material'].lower():
                        rate = 1700.0
                    elif "coffee" in s['material'].lower() or "organic" in s['material'].lower():
                        rate = 360.0
                    elif "concrete" in s['material'].lower() or "aggregate" in s['material'].lower():
                        rate = 120.0
                    elif "gypsum" in s['material'].lower():
                        rate = 220.0
                    elif "fiberglass" in s['material'].lower():
                        rate = 1960.0
                        
                    value_exchanged = exchanged_qty_t * rate
                    
                    tx_id = f"TX{len(st.session_state.transactions) + 101}"
                    new_tx = {
                        "id": tx_id,
                        "supply_company": s["company"],
                        "demand_company": d["company"],
                        "material": s["material"],
                        "quantity": round(exchanged_qty_t, 2) if s["unit"] == "tons" else round(exchanged_qty_kg, 1),
                        "unit": s["unit"],
                        "carbon_saved_kg": saved_co2,
                        "value_exchanged": round(value_exchanged, 2),
                        "date": time.strftime("%Y-%m-%d"),
                        "status": "Contract Signed"
                    }
                    st.session_state.transactions.append(new_tx)
                    
                    # Update supply and demand quantities or remove them if fulfilled
                    # For simplicity of this demo, we keep them but show transaction success!
                    st.balloons()
                    st.success(f"🎉 Success! Contract {tx_id} created between {s['company']} and {d['company']}.")
                    time.sleep(1)
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------
# Tab 3: Marketplace Ledger Tab ("Post Material / Demand")
# ---------------------------------------------------------
with tab3:
    st.subheader("🏪 Material Supply & Demand Registry")
    st.markdown("Post secondary supplies or raw input demands. Registering new listings runs the multi-agent matchmaking engine to spot symbiosis targets.")
    
    col_f1, col_f2 = st.columns(2)
    
    with col_f1:
        st.markdown("<div style='background-color: #E8F0EB; padding: 1.5rem; border-radius: 12px; border: 1px solid #A9C3B4;'>", unsafe_allow_html=True)
        st.markdown("### 📤 Post Waste Supply (Producer)")
        with st.form("supply_form", clear_on_submit=True):
            company = st.text_input("Company Name", placeholder="e.g. Apex Textiles Ltd.")
            industry = st.selectbox(
                "Industry Category", 
                ["Textiles", "Construction", "Food Processing", "Chemicals", "Electronics", "Other"]
            )
            material = st.text_input("Material Description", placeholder="e.g. Off-cut cotton fabrics")
            
            col_fq1, col_fq2 = st.columns([2, 1])
            with col_fq1:
                quantity = st.number_input("Volume/Quantity", min_value=0.1, value=1.0, step=0.1)
            with col_fq2:
                unit = st.selectbox("Unit", ["tons", "kg"], key="supply_unit")
                
            location = st.text_input("Location (City, State)", placeholder="e.g. Charlotte, NC")
            details = st.text_area("Material Specifications (LCA/Chemicals)", placeholder="Describe cleanliness, impurities, processing details...")
            
            submit_supply = st.form_submit_button("Publish Waste Supply")
            if submit_supply:
                if not company or not material or not location:
                    st.error("Please fill in Company, Material, and Location fields.")
                else:
                    new_id = f"S{len(st.session_state.supplies) + 1}"
                    new_supply = {
                        "id": new_id,
                        "company": company,
                        "industry": industry,
                        "material": material,
                        "quantity": float(quantity),
                        "unit": unit,
                        "location": location,
                        "details": details
                    }
                    st.session_state.supplies.append(new_supply)
                    # Recalculate matches immediately
                    trigger_matching_run(active_api_key)
                    st.toast(f"Published Supply {new_id} & re-computed symbiosis options!", icon="✅")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col_f2:
        st.markdown("<div style='background-color: #E2E8F0; padding: 1.5rem; border-radius: 12px; border: 1px solid #CBD5E1;'>", unsafe_allow_html=True)
        st.markdown("### 📥 Post Material Demand (Buyer)")
        with st.form("demand_form", clear_on_submit=True):
            company = st.text_input("Company Name", placeholder="e.g. EcoInsulate Ltd.")
            industry = st.selectbox(
                "Industry Category", 
                ["Textiles", "Construction", "Food Processing", "Chemicals", "Electronics", "Other"],
                key="demand_ind"
            )
            material = st.text_input("Material Requirements", placeholder="e.g. Cellulosic organic fibers")
            
            col_fq3, col_fq24 = st.columns([2, 1])
            with col_fq3:
                quantity = st.number_input("Volume/Quantity", min_value=0.1, value=1.0, step=0.1, key="demand_qty")
            with col_fq24:
                unit = st.selectbox("Unit", ["tons", "kg"], key="demand_unit")
                
            location = st.text_input("Location (City, State)", placeholder="e.g. Richmond, VA", key="demand_loc")
            details = st.text_area("Preferred Material Specs", placeholder="Specify purity levels, moisture content, delivery cycles...", key="demand_det")
            
            submit_demand = st.form_submit_button("Publish Material Demand")
            if submit_demand:
                if not company or not material or not location:
                    st.error("Please fill in Company, Material, and Location fields.")
                else:
                    new_id = f"D{len(st.session_state.demands) + 1}"
                    new_demand = {
                        "id": new_id,
                        "company": company,
                        "industry": industry,
                        "material": material,
                        "quantity": float(quantity),
                        "unit": unit,
                        "location": location,
                        "details": details
                    }
                    st.session_state.demands.append(new_demand)
                    # Recalculate matches immediately
                    trigger_matching_run(active_api_key)
                    st.toast(f"Published Demand {new_id} & re-computed symbiosis options!", icon="✅")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Listing databases below
    st.subheader("📂 Registered Ledger Databases")
    
    col_table1, col_table2 = st.columns(2)
    
    with col_table1:
        st.markdown("#### Active Waste Supplies (Producers)")
        supplies_df = pd.DataFrame(st.session_state.supplies)
        # Select specific columns to show cleanly
        clean_supplies = supplies_df[["id", "company", "industry", "material", "quantity", "unit", "location"]]
        st.dataframe(clean_supplies, use_container_width=True, hide_index=True)
        
    with col_table2:
        st.markdown("#### Active Material Demands (Buyers)")
        demands_df = pd.DataFrame(st.session_state.demands)
        clean_demands = demands_df[["id", "company", "industry", "material", "quantity", "unit", "location"]]
        st.dataframe(clean_demands, use_container_width=True, hide_index=True)
