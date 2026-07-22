import streamlit as st
import numpy as np
import pandas as pd

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Dynamic Compaction Pro | GeoEngine",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. ADVANCED CUSTOM CSS (PRO UI DESIGN)
# ==========================================
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;600&family=Inter:wght@300;400;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', 'Kanit', sans-serif;
    }

    .main {
        background-color: #f4f6f9;
    }

    /* Hero Banner Header */
    .hero-banner {
        background: linear-gradient(135deg, #0a192f 0%, #1e3a8a 50%, #0284c7 100%);
        padding: 30px 35px;
        border-radius: 16px;
        color: #ffffff;
        box-shadow: 0 10px 25px -5px rgba(14, 165, 233, 0.25);
        margin-bottom: 30px;
        position: relative;
        overflow: hidden;
    }
    
    .hero-title {
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
        letter-spacing: -0.5px;
        display: flex;
        align-items: center;
        gap: 12px;
    }
    
    .hero-subtitle {
        font-size: 1rem;
        opacity: 0.88;
        margin-top: 8px;
        font-weight: 300;
    }

    /* Professional Metric Cards */
    .metric-container {
        background: #ffffff;
        border-radius: 14px;
        padding: 22px 20px;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.03);
        border: 1px solid #e2e8f0;
        border-left: 5px solid #0284c7;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .metric-container:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.06);
    }

    .metric-label {
        font-size: 0.82rem;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        margin-bottom: 6px;
    }

    .metric-value {
        font-size: 2.1rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.1;
    }

    .metric-unit {
        font-size: 1rem;
        font-weight: 400;
        color: #64748b;
        margin-left: 4px;
    }

    .metric-subtext {
        font-size: 0.8rem;
        color: #10b981;
        margin-top: 8px;
        font-weight: 500;
    }

    /* Custom Section Headers */
    .section-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #1e293b;
        margin-bottom: 15px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* Style Info Box */
    .info-card {
        background-color: #f0f9ff;
        border: 1px solid #bae6fd;
        border-radius: 12px;
        padding: 20px;
        color: #0369a1;
        margin-top: 15px;
    }

    /* Hide Default Streamlit Menu Extra Padding */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 3. HERO BANNER HEADER
# ==========================================
st.markdown("""
    <div class="hero-banner">
        <div class="hero-title">🏗️ Dynamic Compaction Pro</div>
        <div class="hero-subtitle">ระบบวิเคราะห์และออกแบบงานบดอัดดินด้วยวิธีพลศาสตร์ (Geotechnical Ground Improvement)</div>
    </div>
""", unsafe_allow_html=True)

# ==========================================
# 4. SIDEBAR INPUT CONTROLS
# ==========================================
st.sidebar.markdown("### ⚙️ พารามิเตอร์การออกแบบ")
st.sidebar.markdown("---")

st.sidebar.markdown("#### 1. คุณสมบัติชั้นดินและตุ้มตอก")
soil_type = st.sidebar.selectbox(
    "ประเภทดิน (Soil Stratum)",
    options=[
        "ดินทรายชื้น / ดินกรวด (Pervious / Granular)",
        "ดินทรายอิ่มตัวด้วยน้ำ (Saturated Sand)",
        "ดินขยะ / ดินถม (Landfill / Semi-Cohesive Fills)"
    ]
)

# Automatic default Menard 'n' coefficient selection
if "Pervious" in soil_type:
    default_n = 0.55
elif "Saturated" in soil_type:
    default_n = 0.45
else:
    default_n = 0.35

n_factor = st.sidebar.slider(
    "ค่าสัมประสิทธิ์ Ménard (n factor)", 
    min_value=0.30, max_value=0.80, value=default_n, step=0.05,
    help="ค่า n ขึ้นอยู่กับประเภทดินและความชื้น โดยทั่วไปอยู่ระหว่าง 0.3 - 0.7"
)

weight = st.sidebar.number_input(
    "น้ำหนักลูกตุ้ม Weight (W) [ตัน]", 
    min_value=5.0, max_value=50.0, value=15.0, step=1.0
)

drop_height = st.sidebar.number_input(
    "ระยะตก Drop Height (H) [เมตร]", 
    min_value=5.0, max_value=30.0, value=15.0, step=1.0
)

st.sidebar.markdown("---")
st.sidebar.markdown("#### 2. รูปแบบ Grid และการตอก")

grid_spacing = st.sidebar.slider(
    "ระยะห่างจุดตอก Grid Spacing (S) [เมตร]", 
    min_value=2.0, max_value=10.0, value=5.0, step=0.5
)

drops_per_print = st.sidebar.number_input(
    "จำนวนครั้งที่ตอกต่อจุด (Drops/Print)", 
    min_value=1, max_value=50, value=12
)

# ==========================================
# 5. CORE CALCULATIONS
# ==========================================
# Depth of Improvement (Ménard Equation): D = n * sqrt(W * H)
depth_imp = n_factor * np.sqrt(weight * drop_height)

# Energy per Drop (kJ): E_i = W * H * g  (where W is in metric tons, g ≈ 9.81 m/s²)
energy_per_drop = weight * drop_height * 9.81

# Grid Area (m²)
area_per_print = grid_spacing ** 2

# Total Applied Energy per Unit Area (kJ/m²)
total_energy_area = (energy_per_drop * drops_per_print) / area_per_print

# Estimated Energy Volumetric (kJ/m³)
energy_volumetric = total_energy_area / depth_imp if depth_imp > 0 else 0

# ==========================================
# 6. DASHBOARD METRICS CARDS DISPLAY
# ==========================================
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">ความลึกปรับปรุง (Effective Depth)</div>
            <div class="metric-value">{depth_imp:.2f}<span class="metric-unit">m</span></div>
            <div class="metric-subtext">✓ Ménard Formula</div>
        </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
        <div class="metric-card metric-container">
            <div class="metric-label">พลังงานต่อพื้นที่ (Areal Energy)</div>
            <div class="metric-value">{total_energy_area:.1f}<span class="metric-unit">kJ/m²</span></div>
            <div class="metric-subtext">✓ Grid Area {area_per_print:.1f} m²</div>
        </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">พลังงานต่อปริมาตร (Volumetric Energy)</div>
            <div class="metric-value">{energy_volumetric:.1f}<span class="metric-unit">kJ/m³</span></div>
            <div class="metric-subtext">✓ Depth {depth_imp:.1f} m</div>
        </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
        <div class="metric-container">
            <div class="metric-label">พลังงานตอกต่อครั้ง (Energy/Drop)</div>
            <div class="metric-value">{energy_per_drop:.1f}<span class="metric-unit">kJ</span></div>
            <div class="metric-subtext">✓ {weight:.0f}t × {drop_height:.0f}m</div>
        </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ==========================================
# 7. TABBED INTERFACE FOR VISUALS & SPECS
# ==========================================
tab1, tab2, tab3 = st.tabs([
    "📈 กราฟวิเคราะห์ความลึก & พลังงาน", 
    "🗺️ แผนผังจุดตอก (Grid Layout)", 
    "📋 เกณฑ์และแนวทางการออกแบบ"
])

with tab1:
    st.markdown("<div class='section-title'>📊 ความสัมพันธ์ระหว่างระยะตก (H) และความลึกปรับปรุง (D)</div>", unsafe_allow_html=True)
    
    # Generate Sensitivity Curve Data
    height_range = np.linspace(5, 30, 50)
    df_chart = pd.DataFrame({'Drop Height (m)': height_range})
    
    # Generate curves for various tamper weights
    weights_to_plot = [10, 15, 20, 25, 30]
    for w in weights_to_plot:
        df_chart[f'ลูกตุ้ม {w} ตัน'] = n_factor * np.sqrt(w * height_range)
    
    df_chart = df_chart.set_index('Drop Height (m)')
    
    st.line_chart(df_chart, height=380)

with tab2:
    st.markdown(f"<div class='section-title'>🗺️ ผังจำลองการจัดวางจุดตอก Grid Pattern ({grid_spacing}m × {grid_spacing}m)</div>", unsafe_allow_html=True)
    
    grid_count = 5
    x_coords, y_coords = np.meshgrid(
        np.arange(0, grid_count * grid_spacing, grid_spacing),
        np.arange(0, grid_count * grid_spacing, grid_spacing)
    )
    
    df_grid = pd.DataFrame({
        'ระยะทางแนว X (m)': x_coords.flatten(),
        'ระยะทางแนว Y (m)': y_coords.flatten()
    })
    
    st.scatter_chart(
        df_grid, 
        x='ระยะทางแนว X (m)', 
        y='ระยะทางแนว Y (m)', 
        size=300,
        height=400
    )

with tab3:
    st.markdown("""
    <div class="info-card">
        <h3>📌 เกณฑ์พลังงานที่แนะนำในการออกแบบ (Recommended Applied Energy)</h3>
        <p>การเลือกใช้พลังงานประยุกต์สุทธิ (Applied Energy) ให้เหมาะสมกับประเภทดิน มีความสำคัญอย่างมากต่อประสิทธิภาพการบดอัด:</p>
        <ul>
            <li><b>Granular Soils (ดินทราย / ดินกรวด):</b> 200 - 300 kJ/m³ (หรือประมาณ 1,000 - 2,500 kJ/m²)</li>
            <li><b>Semi-Cohesive Soils (ดินทรายปนเหนียว / ดินตะกอน):</b> 250 - 350 kJ/m³</li>
            <li><b>Landfill / Loose Fills (พื้นที่ถมขยะ / ชั้นดินหลวมมาก):</b> 300 - 600+ kJ/m³</li>
        </ul>
        <hr style="border-color: #bae6fd;">
        <h4>📐 สูตรคำนวณอ้างอิง:</h4>
        <ol>
            <li><b>Ménard Effective Depth:</b> $D = n \\sqrt{W \\cdot H}$</li>
            <li><b>Single Impact Energy:</b> $E_i = W \\cdot H \\cdot 9.81 \\text{ (kJ)}$</li>
            <li><b>Areal Applied Energy:</b> $E_{applied} = \\frac{N_{drops} \\times E_i}{\\text{Grid Area}} \\text{ (kJ/m}^2\\text{)}$</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)