import streamlit as st
import pandas as pd
from services import IntelligenceService, CrawlerService
from components.us_map import render_us_map
from components.intel_table import render_intelligence_table
from components.state_dialog import render_state_dialog
from database import SessionLocal, Intelligence, CrawlerTarget

st.markdown('<h1 class="gradient-header" style="font-size: 2.8rem; margin-bottom: 5px;">🎲 Gaming Intelligence Pro</h1>', unsafe_allow_html=True)
st.markdown('<p style="color: #8e8e93; font-size: 1.1rem; margin-bottom: 25px;">AI-Powered Global Market Dashboard & War Room</p>', unsafe_allow_html=True)

# 1. Fetch DB Stats for KPI Metrics
db = SessionLocal()
try:
    total_intel = db.query(Intelligence).count()
    states_count = db.query(Intelligence.state).distinct().filter(Intelligence.state != None).count()
    crawler_count = db.query(CrawlerTarget).count()
    manual_edits = db.query(Intelligence).filter(Intelligence.is_manually_edited == True).count()
finally:
    db.close()

# Render KPI Columns
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2.5rem; font-weight: 800; color: #ffffff;">{total_intel}</div>
        <div style="font-size: 0.85rem; color: #8e8e93; text-transform: uppercase; margin-top: 5px;">情報庫總量</div>
    </div>
    """, unsafe_allow_html=True)
with col2:
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2.5rem; font-weight: 800; color: #007aff;">{states_count}</div>
        <div style="font-size: 0.85rem; color: #8e8e93; text-transform: uppercase; margin-top: 5px;">涵蓋美國州別</div>
    </div>
    """, unsafe_allow_html=True)
with col3:
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2.5rem; font-weight: 800; color: #34c759;">{crawler_count}</div>
        <div style="font-size: 0.85rem; color: #8e8e93; text-transform: uppercase; margin-top: 5px;">運作中爬蟲</div>
    </div>
    """, unsafe_allow_html=True)
with col4:
    st.markdown(f"""
    <div class="glass-card" style="text-align: center;">
        <div style="font-size: 2.5rem; font-weight: 800; color: #ff9500;">{manual_edits}</div>
        <div style="font-size: 0.85rem; color: #8e8e93; text-transform: uppercase; margin-top: 5px;">人工校對情資</div>
    </div>
    """, unsafe_allow_html=True)

# 2. Interactive Map Section
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.subheader("🗺️ 全美戰情地圖")
st.write("直接在下方地圖點擊任一州別，即可彈窗看詳細情報與手動新增該州資料！")

state_summary = IntelligenceService.get_state_summary()
clicked_state = render_us_map(state_summary)

if clicked_state:
    render_state_dialog(clicked_state)
st.markdown('</div>', unsafe_allow_html=True)

# 3. Filter & Table Section
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.subheader("📋 戰情情報總覽")

# Horizontal filter bar
f_col1, f_col2, f_col3, f_col4 = st.columns(4)
with f_col1:
    filter_state = st.selectbox(
        "篩選州別", 
        ["全部"] + sorted(list(state_summary.keys()))
    )
with f_col2:
    filter_cat = st.selectbox(
        "篩選類別", 
        ["全部", "市場資訊", "法規資訊", "競品動態"]
    )
with f_col3:
    filter_source = st.selectbox(
        "篩選來源", 
        ["全部", "Crawler", "Manual"]
    )
with f_col4:
    search_keyword = st.text_input(
        "搜尋關鍵字 (標題/內容)", 
        placeholder="輸入關鍵字..."
    )

# Fetch filtered dataframe
df = IntelligenceService.get_filtered_df(
    state=filter_state,
    category=filter_cat,
    keyword=search_keyword,
    source_type=filter_source
)

# Render editable table
render_intelligence_table(df)

st.markdown('</div>', unsafe_allow_html=True)
