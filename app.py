"""
Soil Suitability & Crop Recommendation System
Python Implementation using Streamlit

Domain Logic:
- Base Score: 100%
- pH Penalty: -20 pts if outside crop's ideal range
- Standard Deficiency: -15 pts for each nutrient below universal threshold
- Critical Crop Penalty: -10 pts if key nutrient below high demand threshold
"""

import streamlit as st
import pandas as pd
import json
from typing import List, Dict, Any
import io

# ============================================
# DOMAIN LOGIC: THRESHOLDS & CROP SPECS
# ============================================

# Universal Nutrient Thresholds (Deficiency Triggers)
UNIVERSAL_THRESHOLDS = {
    'nitrogen': {
        'value': 20,
        'fert': "Apply Urea Fertilizer",
        'label': "Nitrogen (N)",
        'description': "Urea supplies vital Nitrogen, helping plants grow healthy leaves and stems."
    },
    'phosphorus': {
        'value': 15,
        'fert': "Apply DAP (Diammonium Phosphate)",
        'label': "Phosphorus (P)",
        'description': "DAP gives essential Phosphorus, which helps roots and seeds develop strongly."
    },
    'potassium': {
        'value': 150,
        'fert': "Apply MOP (Muriate of Potash)",
        'label': "Potassium (K)",
        'description': "MOP provides Potassium, making plants more disease-resistant and improving crop quality."
    }
}

# Crop-Specific Ideal Ranges & Key Nutrients
CROP_SPECS = {
    'TOMATO': {
        'ph_min': 6.0,
        'ph_max': 7.0,
        'key': 'potassium',
        'key_thresh': 200,
        'key_label': 'Potassium (K)',
        'emoji': '🍅'
    },
    'WHEAT': {
        'ph_min': 6.0,
        'ph_max': 7.5,
        'key': 'nitrogen',
        'key_thresh': 30,
        'key_label': 'Nitrogen (N)',
        'emoji': '🌾'
    },
    'RICE': {
        'ph_min': 5.0,
        'ph_max': 6.5,
        'key': 'phosphorus',
        'key_thresh': 25,
        'key_label': 'Phosphorus (P)',
        'emoji': '🍚'
    },
    'MAIZE': {
        'ph_min': 5.8,
        'ph_max': 7.0,
        'key': 'nitrogen',
        'key_thresh': 35,
        'key_label': 'Nitrogen (N)',
        'emoji': '🌽'
    }
}

# ============================================
# UTILITY FUNCTIONS
# ============================================

def get_ai_explanation(deficiencies: List[str], recommendations: List[str], crop: str) -> str:
    """
    Generate farmer-friendly AI explanation based on deficiencies and recommendations.
    """
    if not recommendations:
        return f"✅ Excellent news! Your soil has optimal nutrient levels for growing {crop.lower()}. " \
               f"No fertilizer intervention is needed at this time."

    explanation = "Your soil has the following nutrient deficiencies: "
    explanations = []

    for deficiency in deficiencies:
        if "Nitrogen" in deficiency:
            explanations.append("Nitrogen is critical for plant growth - it helps develop healthy leaves and green color")
        elif "Phosphorus" in deficiency:
            explanations.append("Phosphorus strengthens root systems and helps seeds germinate properly")
        elif "Potassium" in deficiency:
            explanations.append("Potassium improves disease resistance and fruit quality")
        elif "pH" in deficiency:
            explanations.append("pH level affects nutrient availability - adjustment is needed for optimal growth")

    explanation += "; ".join(explanations) + ". "

    if recommendations:
        explanation += "Recommended actions: " + "; ".join(recommendations) + "."

    return explanation


def validate_csv(df: pd.DataFrame) -> tuple[bool, str]:
    """
    Validate that CSV has required columns.
    """
    required_columns = ['soil_id', 'nitrogen', 'phosphorus', 'potassium', 'ph_level']
    missing = [col for col in required_columns if col not in df.columns]

    if missing:
        return False, f"Missing required columns: {', '.join(missing)}"

    # Check for empty rows
    if len(df) == 0:
        return False, "CSV file contains no data rows."

    return True, "Valid"


def analyze_soil(row: pd.Series, crop: str) -> Dict[str, Any]:
    """
    Analyze soil data and calculate suitability score.

    Scoring Algorithm:
    - Base Score: 100%
    - pH Penalty: -20 pts if outside crop's ideal range
    - Standard Deficiency: -15 pts for each nutrient below universal threshold
    - Critical Crop Penalty: -10 pts if key nutrient below high demand threshold
    """
    spec = CROP_SPECS[crop]
    score = 100.0
    critical_deficiencies = []
    deficiency_reasons = []
    fertilizer_plan = []
    overall_health = "Optimal"

    # Parse nutrient values
    try:
        nitrogen = float(row['nitrogen'])
        phosphorus = float(row['phosphorus'])
        potassium = float(row['potassium'])
        ph = float(row['ph_level'])
    except (ValueError, TypeError) as e:
        return {
            "soil_id": row.get('soil_id', 'UNKNOWN'),
            "error": f"Invalid numeric values: {str(e)}"
        }

    # ===== STANDARD DEFICIENCY CHECK (Universal Thresholds) =====
    if nitrogen < UNIVERSAL_THRESHOLDS['nitrogen']['value']:
        score -= 15
        critical_deficiencies.append(UNIVERSAL_THRESHOLDS['nitrogen']['label'])
        deficiency_reasons.append(
            f"Nitrogen ({nitrogen} mg/kg) below threshold ({UNIVERSAL_THRESHOLDS['nitrogen']['value']} mg/kg)"
        )
        if UNIVERSAL_THRESHOLDS['nitrogen']['fert'] not in fertilizer_plan:
            fertilizer_plan.append(UNIVERSAL_THRESHOLDS['nitrogen']['fert'])

    if phosphorus < UNIVERSAL_THRESHOLDS['phosphorus']['value']:
        score -= 15
        critical_deficiencies.append(UNIVERSAL_THRESHOLDS['phosphorus']['label'])
        deficiency_reasons.append(
            f"Phosphorus ({phosphorus} mg/kg) below threshold ({UNIVERSAL_THRESHOLDS['phosphorus']['value']} mg/kg)"
        )
        if UNIVERSAL_THRESHOLDS['phosphorus']['fert'] not in fertilizer_plan:
            fertilizer_plan.append(UNIVERSAL_THRESHOLDS['phosphorus']['fert'])

    if potassium < UNIVERSAL_THRESHOLDS['potassium']['value']:
        score -= 15
        critical_deficiencies.append(UNIVERSAL_THRESHOLDS['potassium']['label'])
        deficiency_reasons.append(
            f"Potassium ({potassium} mg/kg) below threshold ({UNIVERSAL_THRESHOLDS['potassium']['value']} mg/kg)"
        )
        if UNIVERSAL_THRESHOLDS['potassium']['fert'] not in fertilizer_plan:
            fertilizer_plan.append(UNIVERSAL_THRESHOLDS['potassium']['fert'])

    # ===== pH PENALTY =====
    if ph < spec['ph_min'] or ph > spec['ph_max']:
        score -= 20
        deficiency_reasons.append(
            f"pH ({ph}) outside ideal range ({spec['ph_min']} - {spec['ph_max']})"
        )

    # ===== CRITICAL CROP PENALTY (Key Nutrient) =====
    key_nutrient_value = 0
    if spec['key'] == 'nitrogen':
        key_nutrient_value = nitrogen
    elif spec['key'] == 'phosphorus':
        key_nutrient_value = phosphorus
    elif spec['key'] == 'potassium':
        key_nutrient_value = potassium

    if key_nutrient_value < spec['key_thresh']:
        score -= 10
        if spec['key_label'] not in critical_deficiencies:
            critical_deficiencies.append(spec['key_label'])
            deficiency_reasons.append(
                f"{spec['key_label']} ({key_nutrient_value} mg/kg) critically low for {crop} "
                f"(threshold: {spec['key_thresh']} mg/kg)"
            )

    # Ensure score doesn't go below 0
    score = max(score, 0)

    # Determine overall health
    if score >= 90:
        overall_health = "Optimal"
    elif score >= 75:
        overall_health = "Deficient"
    else:
        overall_health = "Critical"

    # Build recommendation text
    recommendation_text = ". ".join(fertilizer_plan) if fertilizer_plan else "No fertilizer application needed."

    # Get AI explanation
    ai_explanation = get_ai_explanation(critical_deficiencies, fertilizer_plan, crop)

    # Return mandatory JSON schema
    return {
        "soil_id": row['soil_id'],
        "target_crop": crop,
        "health_metrics": {
            "overall_health": overall_health,
            "critical_deficiencies": critical_deficiencies
        },
        "recommendation": {
            "fertilizer_plan": recommendation_text,
            "suitability_score": round(score, 1)
        },
        "ai_explanation": ai_explanation,
        "_metadata": {
            "deficiency_details": deficiency_reasons,
            "nitrogen_mg_kg": nitrogen,
            "phosphorus_mg_kg": phosphorus,
            "potassium_mg_kg": potassium,
            "ph_level": ph
        }
    }


def get_health_color(health_status: str) -> str:
    """
    Get color for health status badge.
    """
    colors = {
        "Optimal": "#d4edda",
        "Deficient": "#fff3cd",
        "Critical": "#f8d7da"
    }
    return colors.get(health_status, "#e2e3e5")


def get_badge_color(health_status: str) -> str:
    """
    Get badge color for health status.
    """
    colors = {
        "Optimal": "#28a745",
        "Deficient": "#ffc107",
        "Critical": "#dc3545"
    }
    return colors.get(health_status, "#6c757d")


# ============================================
# STREAMLIT UI
# ============================================

# Page configuration
st.set_page_config(
    page_title="Soil Suitability Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .header {
        background: linear-gradient(135deg, #22657a 0%, #369bd7 100%);
        color: white;
        padding: 2rem;
        border-radius: 8px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .soil-card {
        border-left: 5px solid;
        border-radius: 8px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    
    .optimal {
        background-color: #d4edda;
        border-left-color: #28a745;
    }
    
    .deficient {
        background-color: #fff3cd;
        border-left-color: #ffc107;
    }
    
    .critical {
        background-color: #f8d7da;
        border-left-color: #dc3545;
    }
    
    .json-output {
        background-color: #1e1e1e;
        color: #00ff00;
        padding: 1.5rem;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        font-size: 0.9em;
        overflow-x: auto;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="header">
    <h1>🌱 Soil Suitability & Crop Recommendation System</h1>
    <p>AI-Powered Fertilizer Recommendations for Farmers</p>
</div>
""", unsafe_allow_html=True)

# Sidebar configuration
st.sidebar.title("📋 Configuration")
st.sidebar.markdown("---")

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🎯 Select Target Crop")
    crop = st.selectbox(
        "Choose a crop:",
        options=list(CROP_SPECS.keys()),
        format_func=lambda x: f"{CROP_SPECS[x]['emoji']} {x}",
        key="crop_select"
    )

with col2:
    st.subheader("📁 Upload Soil Data")
    uploaded_file = st.file_uploader(
        "Upload CSV file with soil data",
        type="csv",
        key="csv_upload"
    )

st.markdown("---")

# Display crop specifications
with st.expander("📊 Crop Specifications for Selected Crop", expanded=False):
    spec = CROP_SPECS[crop]
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("pH Min", spec['ph_min'])
    with col2:
        st.metric("pH Max", spec['ph_max'])
    with col3:
        st.metric("Key Nutrient", spec['key_label'])
    with col4:
        st.metric("Key Threshold", f"{spec['key_thresh']} mg/kg")

st.markdown("---")

# Process uploaded file
results = []
error_occurred = False

if uploaded_file is not None and crop:
    try:
        # Read CSV
        df = pd.read_csv(uploaded_file)

        # Validate
        is_valid, message = validate_csv(df)
        if not is_valid:
            st.error(f"❌ Validation Error: {message}")
            error_occurred = True
        else:
            # Analyze each soil sample
            with st.spinner("Analyzing soil samples..."):
                for idx, row in df.iterrows():
                    result = analyze_soil(row, crop)
                    if "error" not in result:
                        results.append(result)
                    else:
                        st.warning(f"Row {idx + 2}: {result['error']}")

            if results:
                # Display Results Section
                st.subheader("✨ Analysis Results")
                st.info(f"📈 Analyzed {len(results)} soil sample(s) for {CROP_SPECS[crop]['emoji']} {crop}")

                # Display soil cards
                for result in results:
                    health_status = result['health_metrics']['overall_health']
                    card_class = health_status.lower()
                    
                    # Create colored card
                    st.markdown(f"""
                    <div class="soil-card {card_class}">
                        <h4>🌱 {result['soil_id']}</h4>
                        <p><b>Target Crop:</b> {result['target_crop']}</p>
                        <p><b>Suitability Score:</b> <span style="font-size: 1.2em; font-weight: bold;">{result['recommendation']['suitability_score']}%</span></p>
                        <p><b>Overall Health:</b> 
                            <span style="
                                background-color: {get_badge_color(health_status)};
                                color: white;
                                padding: 4px 12px;
                                border-radius: 20px;
                                font-weight: bold;
                            ">{health_status}</span>
                        </p>
                    </div>
                    """, unsafe_allow_html=True)

                    # Display details in expandable section
                    with st.expander(f"📋 Details for {result['soil_id']}"):
                        col1, col2 = st.columns(2)

                        with col1:
                            st.write("**Nutrient Levels:**")
                            st.write(f"- Nitrogen (N): {result['_metadata']['nitrogen_mg_kg']} mg/kg")
                            st.write(f"- Phosphorus (P): {result['_metadata']['phosphorus_mg_kg']} mg/kg")
                            st.write(f"- Potassium (K): {result['_metadata']['potassium_mg_kg']} mg/kg")
                            st.write(f"- pH Level: {result['_metadata']['ph_level']}")

                        with col2:
                            st.write("**Deficiency Analysis:**")
                            if result['health_metrics']['critical_deficiencies']:
                                for deficiency in result['health_metrics']['critical_deficiencies']:
                                    st.write(f"⚠️ {deficiency}")
                            else:
                                st.write("✅ No critical deficiencies")

                        st.write("**Fertilizer Recommendation:**")
                        st.info(result['recommendation']['fertilizer_plan'])

                        st.write("**AI Explanation:**")
                        st.markdown(f"*{result['ai_explanation']}*")

                        st.write("**Deficiency Details:**")
                        for detail in result['_metadata']['deficiency_details']:
                            st.write(f"- {detail}")

                # Display JSON Output Section
                st.markdown("---")
                st.subheader("📋 Mandatory JSON Output")

                col1, col2 = st.columns([4, 1])
                with col2:
                    json_str = json.dumps(results, indent=2)
                    st.download_button(
                        label="📥 Download JSON",
                        data=json_str,
                        file_name=f"soil_analysis_{crop}.json",
                        mime="application/json"
                    )

                st.markdown('<div class="json-output">', unsafe_allow_html=True)
                st.code(json.dumps(results, indent=2), language="json")
                st.markdown('</div>', unsafe_allow_html=True)

                # Display Summary Statistics
                st.markdown("---")
                st.subheader("📊 Summary Statistics")

                col1, col2, col3, col4 = st.columns(4)

                with col1:
                    optimal_count = sum(1 for r in results if r['health_metrics']['overall_health'] == 'Optimal')
                    st.metric("Optimal Soils", optimal_count, delta=f"{optimal_count}/{len(results)}")

                with col2:
                    deficient_count = sum(1 for r in results if r['health_metrics']['overall_health'] == 'Deficient')
                    st.metric("Deficient Soils", deficient_count, delta=f"{deficient_count}/{len(results)}")

                with col3:
                    critical_count = sum(1 for r in results if r['health_metrics']['overall_health'] == 'Critical')
                    st.metric("Critical Soils", critical_count, delta=f"{critical_count}/{len(results)}")

                with col4:
                    avg_score = sum(r['recommendation']['suitability_score'] for r in results) / len(results)
                    st.metric("Average Score", f"{avg_score:.1f}%")

    except pd.errors.ParserError:
        st.error("❌ Error: Could not parse CSV file. Please ensure it's a valid CSV format.")
        error_occurred = True
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        error_occurred = True

elif uploaded_file is None or not crop:
    # Show sample data
    st.info("👇 Upload a CSV file to get started!")

    st.subheader("📝 Sample CSV Format")
    sample_csv = """soil_id,nitrogen,phosphorus,potassium,ph_level
SOIL_001,25,20,180,6.5
SOIL_002,12,18,160,6.2
SOIL_003,35,22,220,6.8
SOIL_004,10,8,140,5.5
SOIL_005,28,19,190,6.3"""

    st.code(sample_csv, language="csv")

    st.download_button(
        label="📥 Download Sample CSV",
        data=sample_csv,
        file_name="sample_soil_data.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9em; margin-top: 2rem;">
    <p>🌍 Soil Suitability & Crop Recommendation System | Built for Sustainable Agriculture</p>
    <p>Domain Logic: Exact thresholds per specification | AI-Powered Farmer-Friendly Insights</p>
</div>
""", unsafe_allow_html=True)